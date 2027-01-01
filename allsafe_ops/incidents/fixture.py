"""Private mock appliance. Values are data only. No network, filesystem or provider."""

import random
from dataclasses import dataclass

from . import catalog

VERSION = 1
CONTROLS = {
    "service": ("running", "stopped"),
    "listen": ("8100", "8200", "8300"),
    "upstream": ("8100", "8200", "8300"),
    "route": ("/v1", "/v2", "/v3"),
    "forward": ("/v1", "/v2", "/v3"),
    "monitor": ("transaction", "process", "off"),
    "access": ("private", "public"),
}
PROBES = {
    "request": "Test a client transaction",
    "status": "Inspect service and listener",
    "proxy": "Read proxy trace",
    "local": "Query local application",
    "health": "Compare monitoring and control route",
    "visitor": "Test guest access",
    "boot": "Inspect startup configuration",
}
ALL_CONTROLS = {**CONTROLS, **catalog.OPTIONS}
ALL_PROBES = {**PROBES, **catalog.PROBES}


def rotation(env, category):
    env["rotation"] = category
    for key in ("baseline", "running", "saved"):
        env[key].update(catalog.BASE)


def template(env, level):
    return catalog.CASES.get(env["plan"]["code"], TEMPLATES[level])


CLIENTS = (
    ("Bayline Supply", "Warehouse", "dispatch"),
    ("Southport Trading", "Fulfilment", "orders"),
    ("Cebu Textiles", "Production", "inventory"),
)


@dataclass(frozen=True)
class Template:
    code: str
    category: str
    cause: str
    explanation: str
    hints: tuple[str, ...]
    followup: str


TEMPLATES = {
    "beginner": Template(
        "B01",
        "application",
        "The application was stopped.",
        "The proxy could not reach the service. Start the application and keep it enabled at startup.",
        (
            "Compare a customer request with the control route.",
            "Check whether the application is available behind the proxy.",
            "Compare the service state with the listener and the proxy target.",
            "A configured port does not imply a running listener.",
            "Restore service availability and check its startup state. Then test a new transaction.",
        ),
        "linux/14",
    ),
    "intermediate": Template(
        "I15",
        "web",
        "The proxy targeted an unused port.",
        "The application was healthy locally. Route the proxy to its listener or move the listener to the agreed upstream.",
        (
            "Compare direct and proxied requests.",
            "Trace the connection between the proxy and the application.",
            "Compare the proxy trace with the listener inventory.",
            "A refused upstream connection can produce a 502 while local checks pass.",
            "Align the two ports in persistent settings. Verify both routes and a denied visitor.",
        ),
        "linux/14",
    ),
    "advanced": Template(
        "A26",
        "web",
        "The upstream port and forwarded API prefix both diverged from the application.",
        "Fix transport and routing together. Align the port pair and the two prefixes. A healthy summary alone does not prove writes work.",
        (
            "Check both summary and write behavior.",
            "Trace transport separately from request routing.",
            "Compare local and forwarded requests at both layers.",
            "The summary route is independent of the API prefix. A 404 after restoring transport suggests another mismatch.",
            "Make the upstream and listener agree. Match the forwarded prefix to the application. Verify a durable write and readback.",
        ),
        "placements/services",
    ),
}


def other(rng, key, value):
    return rng.choice([x for x in CONTROLS[key] if x != value])


def provision(seed):
    rng = random.Random(seed)
    company, team, service = rng.choice(CLIENTS)
    port = rng.choice(CONTROLS["listen"])
    prefix = rng.choice(CONTROLS["route"])
    config = dict(
        service="running",
        listen=port,
        upstream=port,
        route=prefix,
        forward=prefix,
        monitor="transaction",
        access="private",
    )
    return dict(
        version=VERSION,
        company=company,
        team=team,
        service=service,
        records=rng.randint(101, 999),
        baseline=config,
        running=config.copy(),
        saved=config.copy(),
        unsafe=False,
        control=200,
    )


def generate(env, difficulty, seed):
    if env.get("rotation"):
        code = catalog.choose(difficulty, env["rotation"], seed)
        if code:
            return dict(code=code, delta=catalog.delta(code))
    rng = random.Random(seed + "-fault")
    spec = TEMPLATES[difficulty]
    base = env["baseline"]
    if spec.code == "B01":
        delta = {"service": "stopped"}
    else:
        delta = {"upstream": other(rng, "upstream", base["upstream"])}
        if spec.code == "A26":
            key = rng.choice(["route", "forward"])
            delta[key] = other(rng, key, base[key])
    return dict(code=spec.code, delta=delta)


def approved(env, difficulty, plan):
    if (
        not isinstance(plan, dict)
        or set(plan) != {"code", "delta"}
        or not isinstance(plan["delta"], dict)
        or env["version"] != VERSION
        or not isinstance(plan["code"], str)
    ):
        return False
    if plan["code"] in catalog.CASES:
        return (
            env.get("rotation") in catalog.ROTATIONS
            and plan["code"] in catalog.eligible(difficulty, env["rotation"])
            and all(env["baseline"].get(k) == v for k, v in catalog.BASE.items())
            and plan["delta"] == catalog.delta(plan["code"])
        )
    if plan["code"] != TEMPLATES[difficulty].code or env.get("rotation") not in (
        None,
        "rotation",
    ):
        return False
    keys = set(plan["delta"])
    allowed = {
        "B01": [{"service"}],
        "I15": [{"upstream"}],
        "A26": [{"upstream", "route"}, {"upstream", "forward"}],
    }
    return keys in allowed[plan["code"]] and all(
        value in CONTROLS[k] and env["baseline"][k] != value
        for k, value in plan["delta"].items()
    )


def apply(env, plan):
    env["plan"] = plan
    for layer in ("running", "saved"):
        env[layer].update(plan["delta"])


def change(env, key, value, persist):
    if key not in env["baseline"] or value not in ALL_CONTROLS.get(key, ()):
        raise ValueError("Unknown mock setting.")
    env["running"][key] = value
    if persist:
        env["saved"][key] = value
    if key == "access" and value == "public":
        env["unsafe"] = True


def request(config, records, *, direct=False, visitor=False):
    if config["service"] != "running" or (
        not direct and config["listen"] != config["upstream"]
    ):
        return 502, 502, None
    if visitor and config["access"] != "public":
        return 403, 403, None
    if not direct and config["forward"] != config["route"]:
        return 200, 404, None
    if "startup" in config:
        error = catalog.failure(config)
        if error:
            return 200, error, None
    # Scrap ledger per request. Never mutate the source records.
    ledger = {records: "previous"}
    ledger[records + 1] = "accepted"
    return 200, 201, records + 1 if ledger.get(records + 1) == "accepted" else None


def probe(env, name):
    c = env["running"]
    count = env["records"]
    read, write, result = request(c, count)
    if name in catalog.PROBES and env.get("rotation"):
        return catalog.inspect(c, name)
    if name == "request":
        return f"GET summary → {read} · POST entry → {write} · readback {result or 'unavailable'}"
    if name == "status":
        bound = c["listen"] if c["service"] == "running" else "none"
        return f"Application {c['service']} · listener {bound} · configured port {c['listen']}"
    if name == "proxy":
        return f"Proxy → localhost:{c['upstream']}{c['forward']}/entry · HTTP {write}"
    if name == "local":
        code = request(c, count, direct=True)[1]
        return f"Local POST {c['route']}/entry → {code if code != 502 else 'connection refused'}"
    if name == "health":
        signal = {
            "off": "silent",
            "process": "green" if c["service"] == "running" else "red",
            "transaction": "green" if write == 201 else "red",
        }[c["monitor"]]
        return (
            f"Monitor {c['monitor']} · {signal} · control route HTTP {env['control']}"
        )
    if name == "visitor":
        return (
            f"Unauthenticated GET summary → HTTP {request(c, count, visitor=True)[0]}"
        )
    if name == "boot":
        return "Startup profile · " + " · ".join(
            f"{k}={v}" for k, v in env["saved"].items()
        )
    raise ValueError("Unknown probe.")


def ticket(env):
    team = env["team"]
    service = env["service"]
    status = request(env["running"], env["records"])[1]
    return dict(
        title=f"{team} cannot save {service} entries",
        client=env["company"],
        service=service,
        environment="Isolated Linux model",
        priority="P2",
        severity="Major",
        symptoms=f"The portal returns HTTP {status} on a new entry.",
        impact=f"{team} staff must queue updates manually. Other teams can still sign in.",
        observation="The last shift could save a record and retrieve it immediately.",
        monitoring="Transaction alarm active. Control route available."
        if env["running"]["monitor"] == "transaction"
        else "Dashboard green. Control route available.",
        expected="Summary returns 200. A new entry returns 201 and can be read back. Visitors receive 403. Preserve monitoring and startup behavior.",
    )


def debrief(env, difficulty):
    spec = template(env, difficulty)
    before = env["baseline"]
    return dict(
        cause=spec.cause,
        resolution=spec.explanation,
        followup=spec.followup,
        reference=[f"{k} · {v} → {before[k]}" for k, v in env["plan"]["delta"].items()],
    )
