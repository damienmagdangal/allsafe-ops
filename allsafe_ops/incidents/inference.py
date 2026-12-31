"""Bounded local structured inference. No arbitrary endpoint, tools or free-form output."""

import http.client
import json
import os
import re
import socket
import threading
from dataclasses import dataclass
from datetime import datetime, timedelta
from time import monotonic

from fastapi import HTTPException

from ..db import audit, digest, localday, transaction

POLICY = "local-v1"
TIMEOUT = 15
CONTEXT = 2048
OUTPUT = 128
MAX_BYTES = 65536


@dataclass(frozen=True)
class Config:
    provider: str
    model: str
    digest: str
    daily: int


def config():
    provider = os.getenv("ALLSAFE_OPS_INCIDENT_AI", "off")
    try:
        daily = int(os.getenv("ALLSAFE_OPS_AI_DAILY", "6"))
    except ValueError:
        return None
    if not 1 <= daily <= 24:
        return None
    if provider == "mock":
        return Config("mock", "test-double", "", daily)
    model = os.getenv("ALLSAFE_OPS_OLLAMA_MODEL", "")
    digest = os.getenv("ALLSAFE_OPS_OLLAMA_DIGEST", "")
    if (
        provider == "ollama"
        and os.getenv("ALLSAFE_OPS_OLLAMA_OFFLINE") == "1"
        and re.fullmatch(r"[a-z0-9][a-z0-9_.-]{0,62}:[a-z0-9][a-z0-9_.-]{0,47}", model)
        and "cloud" not in model
        and re.fullmatch("[0-9a-f]{64}", digest)
    ):
        return Config("ollama", model, digest, daily)
    return None


@dataclass(frozen=True)
class Proposal:
    purpose: str
    instruction: str
    context: dict
    fields: dict[str, tuple[str, ...]]

    def schema(self):
        return dict(
            type="object",
            additionalProperties=False,
            required=list(self.fields),
            properties={
                k: dict(type="string", enum=list(values))
                for k, values in self.fields.items()
            },
        )

    def check(self, value):
        if (
            not isinstance(value, dict)
            or value.keys() != self.fields.keys()
            or any(
                type(value[k]) is not str or value[k] not in allowed
                for k, allowed in self.fields.items()
            )
        ):
            raise ValueError("Outside approved choices")
        return value


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate keys")
    return obj


def decode(raw):
    obj = json.loads(raw, object_pairs_hook=unique)
    if not isinstance(obj, dict):
        raise ValueError("Expected an object")
    return obj


def exchange(path, body, deadline):
    """One loopback request. No proxy environment, redirects or retry."""
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise TimeoutError
    client = http.client.HTTPConnection("127.0.0.1", 11434, timeout=remaining)
    client.connect()
    sock = client.sock

    def interrupt():
        try:
            sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass

    timer = threading.Timer(max(0, deadline - monotonic()), interrupt)
    timer.daemon = True
    timer.start()
    try:
        client.request(
            "POST" if body else "GET",
            path,
            json.dumps(body).encode() if body else None,
            {"Content-Type": "application/json", "Connection": "close"},
        )
        with client.getresponse() as response:
            if (
                response.status != 200
                or response.headers.get_content_type() != "application/json"
            ):
                raise ValueError("Invalid response")
            declared = response.length
            raw = response.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES or (declared is not None and len(raw) != declared):
                raise ValueError("Invalid response size")
            if monotonic() > deadline:
                raise TimeoutError
            return decode(raw)
    finally:
        timer.cancel()
        client.close()


@dataclass(frozen=True)
class Reply:
    content: str
    inputs: int
    outputs: int


def mock(cfg, proposal, deadline):
    return Reply(
        json.dumps({k: values[0] for k, values in proposal.fields.items()}), 0, 0
    )


def ollama(cfg, proposal, deadline):
    listing = exchange("/api/tags", None, deadline)
    if "error" in listing or not isinstance(listing.get("models"), list):
        raise ValueError("Invalid model catalog")
    catalog = listing["models"]
    matches = [m for m in catalog if m["name"] == cfg.model]
    if (
        len(matches) != 1
        or matches[0].get("digest") != cfg.digest
        or matches[0].get("remote_model")
        or matches[0].get("remote_host")
        or matches[0].get("details", {}).get("format") != "gguf"
    ):
        raise ValueError("Unapproved model")
    prompt = (
        proposal.instruction
        + " Return JSON only. "
        + json.dumps(
            {"context": proposal.context, "allowed": proposal.fields},
            separators=(",", ":"),
        )
    )
    if len(prompt.encode()) > 1536:
        raise ValueError("Prompt too long")
    result = exchange(
        "/api/generate",
        dict(
            model=cfg.model,
            stream=False,
            keep_alive=0,
            format=proposal.schema(),
            prompt=prompt,
            options=dict(num_ctx=CONTEXT, num_predict=OUTPUT, temperature=0),
        ),
        deadline,
    )
    if (
        "error" in result
        or result["done"] is not True
        or result.get("done_reason") != "stop"
        or result.get("model") != cfg.model
        or result.get("remote_model")
        or result.get("remote_host")
    ):
        raise ValueError("Incomplete local response")
    return Reply(result["response"], result["prompt_eval_count"], result["eval_count"])


PROVIDERS = {"mock": mock, "ollama": ollama}


def usage(db, uid, stamp):
    cfg = config()
    if not cfg:
        return None
    day = str(localday(datetime.fromisoformat(stamp)))
    used, all_used = db.execute(
        """SELECT count(*) FILTER(WHERE uid=?),count(*)
        FROM incident_inference WHERE day=?""",
        (uid, day),
    ).fetchone()
    return dict(
        provider=cfg.provider,
        remaining=max(0, min(cfg.daily - used, 48 - all_used)),
        limit=cfg.daily,
    )


@dataclass(frozen=True)
class Job:
    id: int
    config: Config
    proposal: Proposal


def previous(db, uid, purpose, reference):
    return db.execute(
        """SELECT * FROM incident_inference WHERE uid=? AND purpose=? AND reference=?""",
        (uid, purpose, digest(reference)),
    ).fetchone()


def reserve(db, uid, reference, request, stamp, proposal):
    """Commit the full call allowance before inference. Never retry an uncertain call."""
    moment = datetime.fromisoformat(stamp)
    if db.execute("SELECT killed FROM settings").fetchone()[0]:
        raise HTTPException(503, "Emergency stop is active.")
    db.execute(
        """UPDATE incident_inference SET decision='interrupted'
        WHERE decision='pending' AND started<=?""",
        ((moment - timedelta(seconds=TIMEOUT + 5)).isoformat(),),
    )
    row = previous(db, uid, proposal.purpose, reference)
    if row:
        if row["request"] != digest(request):
            raise HTTPException(409, "This request key has different options.")
        if row["decision"] == "pending":
            raise HTTPException(
                409, "Local analysis is in progress. Try again shortly."
            )
        return None
    cfg = config()
    if not cfg or not usage(db, uid, stamp)["remaining"]:
        return None
    if db.execute(
        "SELECT 1 FROM incident_inference WHERE decision='pending'"
    ).fetchone():
        raise HTTPException(
            409, "The local model is busy. Try again or use offline practice."
        )
    key = db.execute(
        """INSERT INTO incident_inference(uid,purpose,reference,request,day,started,
        provider,model,policy,decision) VALUES(?,?,?,?,?,?,?,?,?,'pending')""",
        (
            uid,
            proposal.purpose,
            digest(reference),
            digest(request),
            str(localday(moment)),
            stamp,
            cfg.provider,
            cfg.model,
            POLICY,
        ),
    ).lastrowid
    audit(db, "incident.inference.reserved", uid, detail=proposal.purpose)
    return Job(key, cfg, proposal)


def run(job):
    if job is None:
        return
    start = monotonic()
    counts = (None, None)
    approved = None
    try:
        reply = PROVIDERS[job.config.provider](
            job.config, job.proposal, start + TIMEOUT
        )
        if monotonic() - start > TIMEOUT:
            raise TimeoutError
        if (
            type(reply.inputs) is not int
            or type(reply.outputs) is not int
            or not 0 <= reply.inputs <= CONTEXT
            or not 0 <= reply.outputs <= OUTPUT
            or not isinstance(reply.content, str)
            or len(reply.content) > 512
        ):
            raise ValueError("Invalid completion")
        counts = (reply.inputs, reply.outputs)
        approved = json.dumps(job.proposal.check(decode(reply.content)))
        decision = "accepted"
    except TimeoutError:
        decision = "timeout"
    except (OSError, http.client.HTTPException):
        decision = "unavailable"
    except (
        KeyError,
        TypeError,
        ValueError,
        AttributeError,
        RecursionError,
        OverflowError,
    ):
        decision = "invalid"
    elapsed = int((monotonic() - start) * 1000)
    with transaction() as db:
        if db.execute("SELECT killed FROM settings").fetchone()[0]:
            decision = "stopped"
            approved = None
        row = db.execute(
            """UPDATE incident_inference SET decision=?,selection=?,latency_ms=?,
            input_tokens=?,output_tokens=? WHERE id=? AND decision='pending' RETURNING uid""",
            (decision, approved, elapsed, *counts, job.id),
        ).fetchone()
        if row:
            audit(
                db,
                "incident.inference." + decision,
                row["uid"],
                detail=job.proposal.purpose,
            )
