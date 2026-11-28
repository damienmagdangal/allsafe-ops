"""Transactional event creation and pinned, single-hop, bounded delivery."""

import tempfile
from pathlib import Path

import hashlib
import hmac
import http.client
import ipaddress
import json
import os
import socket
import ssl
import time
import uuid
from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field
from .db import now, transaction
from .security import Input

TICKET_EVENTS = (
    "ticket.created",
    "ticket.assigned",
    "ticket.status_changed",
    "ticket.escalated",
    "ticket.validation_passed",
    "ticket.validation_failed",
    "ticket.closed",
)
EVENTS = (
    *TICKET_EVENTS,
    "lab.provision_failed",
    "lab.recovery_failed",
    "documentation.draft_ready",
    "assessment.completed",
    "learning.milestone_completed",
    "report.daily",
    "report.weekly",
    "system.automation_paused",
    "system.automation_resumed",
    "integration.test",
)


class TicketData(Input):
    ticket_id: str = Field(pattern=r"^(INC|SR|CHG)-\d{4}-\d{4,}$")
    title: str = Field(min_length=1, max_length=160)
    priority: Literal["P1", "P2", "P3", "P4"]
    severity: Literal["critical", "high", "medium", "low"]
    hostname: str = Field(pattern=r"^allsafe-[a-z0-9-]+$")
    service: str = Field(max_length=100)
    status: str = Field(max_length=24)
    assigned_team: Literal["Infrastructure Operations"]


class ReportData(Input):
    tickets: int = Field(ge=0)
    assessments: int = Field(ge=0)


class ReferenceData(Input):
    reference: str = Field(pattern=r"^[A-Za-z0-9_-]{1,80}$")


def emit(db, event, correlation, data=None):
    if event not in EVENTS:
        raise ValueError("Unsupported event")
    cls = (
        TicketData
        if event in TICKET_EVENTS
        else ReportData
        if event.startswith("report.")
        else ReferenceData
    )
    safe = cls.model_validate(
        data if data is not None else {"reference": correlation}
    ).model_dump()
    eid = str(uuid.uuid4())
    body = {
        "schema_version": "1.0",
        "event_id": eid,
        "event_type": event,
        "occurred_at": now(),
        "source": "allsafe-ops",
        "correlation_id": correlation,
        "data": safe,
    }
    setting = db.execute("SELECT integration,subscriptions FROM settings").fetchone()
    state = "pending" if setting[0] and event in json.loads(setting[1]) else "internal"
    db.execute(
        "INSERT INTO events(id,type,at,payload,state) VALUES(?,?,?,?,?)",
        (
            eid,
            event,
            body["occurred_at"],
            json.dumps(body, separators=(",", ":"), ensure_ascii=False),
            state,
        ),
    )
    return eid


def header_token():
    path = os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN_FILE")
    if not path:
        return os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN", "")
    try:
        value = Path(path).read_text(encoding="ascii").strip()
    except (OSError, UnicodeError) as exc:
        raise ValueError("Shared-secret file unavailable.") from exc
    return value


def rotate_header_token(value):
    target = os.getenv("ALLSAFE_OPS_WEBHOOK_TOKEN_FILE")
    if not target:
        raise ValueError("Configure an operator-owned secret file to enable rotation.")
    if not 24 <= len(value) <= 256 or not all(33 <= ord(c) <= 126 for c in value):
        raise ValueError("Use 24–256 printable ASCII characters without spaces.")
    path = Path(target)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        try:
            temp.write(value.encode("ascii"))
            temp.flush()
            os.fsync(temp.fileno())
        except BaseException:
            temp.close()
            os.unlink(temp.name)
            raise
    try:
        os.replace(temp.name, path)
    finally:
        Path(temp.name).unlink(missing_ok=True)


def destination():
    url = urlsplit(os.getenv("ALLSAFE_OPS_WEBHOOK_URL", ""))
    address = ipaddress.ip_address(os.environ.get("ALLSAFE_OPS_WEBHOOK_IP", ""))
    if (
        url.scheme not in ("https", "http")
        or not url.hostname
        or url.username
        or url.password
        or url.query
        or url.fragment
        or not url.path.startswith("/")
        or any(ord(c) < 33 or ord(c) > 126 for c in url.geturl())
    ):
        raise ValueError("Invalid approved destination.")
    if (
        address.is_link_local
        or address.is_multicast
        or address.is_unspecified
        or address.is_reserved
        or getattr(address, "ipv4_mapped", None)
        or str(address) in ("100.100.100.200", "168.63.129.16")
    ):
        raise ValueError("Address cannot receive events.")
    if url.scheme == "http" and not (address.is_private or address.is_loopback):
        raise ValueError("Use HTTPS for external destinations.")
    if len(header_token()) < 24:
        raise ValueError("Set a shared secret of at least 24 characters.")
    return url, address


def headers(body):
    result = {
        "Content-Type": "application/json",
        "X-Allsafe-Token": header_token(),
    }
    key = os.getenv("ALLSAFE_OPS_WEBHOOK_HMAC")
    if key:
        stamp = str(int(time.time()))
        result.update(
            {
                "X-Allsafe-Timestamp": stamp,
                "X-Allsafe-Signature": "sha256="
                + hmac.new(
                    key.encode(), stamp.encode() + b"." + body, hashlib.sha256
                ).hexdigest(),
            }
        )
    return result


def deliver(payload):
    url, ip = destination()
    port = url.port or (443 if url.scheme == "https" else 80)
    records = socket.getaddrinfo(url.hostname, port, type=socket.SOCK_STREAM)
    if ip not in {ipaddress.ip_address(r[4][0]) for r in records}:
        raise ValueError("Destination address changed.")
    conn = http.client.HTTPConnection(url.hostname, port, timeout=5)
    try:
        conn.sock = socket.create_connection((str(ip), port), timeout=5)
        if url.scheme == "https":
            conn.sock = ssl.create_default_context().wrap_socket(
                conn.sock, server_hostname=url.hostname
            )
        body = payload.encode()
        conn.request("POST", url.path, body, headers(body))
        return conn.getresponse().status
    finally:
        conn.close()


def send_one():
    with transaction() as db:
        row = db.execute(
            "SELECT * FROM events WHERE state='pending' AND due<=? AND (SELECT integration FROM settings)=1 ORDER BY at,rowid LIMIT 1",
            (time.time(),),
        ).fetchone()
        if not row:
            return
        # A lease expires after a crashed sender. The original event ID is retained.
        db.execute("UPDATE events SET due=? WHERE id=?", (time.time() + 60, row["id"]))
    try:
        status = deliver(row["payload"])
        success = 200 <= status < 300
        result = f"HTTP {status}"
    except (OSError, ValueError, http.client.HTTPException, KeyError):
        success = False
        result = "Destination or transport error"
    attempt = row["attempts"] + 1
    state = "acknowledged" if success else "failed" if attempt >= 5 else "pending"
    with transaction() as db:
        db.execute(
            "UPDATE events SET state=?,attempts=?,result=?,due=? WHERE id=?",
            (state, attempt, result, time.time() + 15 * 2 ** (attempt - 1), row["id"]),
        )
        db.execute(
            "INSERT INTO deliveries(event,at,attempt,result) VALUES(?,?,?,?)",
            (row["id"], now(), attempt, result),
        )
