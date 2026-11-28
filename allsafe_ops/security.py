import os
import secrets
import time

from fastapi import Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field

from .db import audit, digest, password_hash, transaction


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=False)


class Login(Input):
    name: str = Field(min_length=1, max_length=40)
    password: str = Field(min_length=1, max_length=200)


def authenticate(request: Request):
    token = request.cookies.get("allsafe_session", "")
    with transaction() as db:
        row = db.execute(
            "SELECT users.id,users.name,users.role,users.weekly,users.theme,sessions.csrf,sessions.token FROM sessions JOIN users ON uid=users.id WHERE token=? AND expires>?",
            (digest(token), time.time()),
        ).fetchone()
    if not row:
        raise HTTPException(401, "Sign in to Allsafe Ops.")
    if request.method not in ("GET", "HEAD") and not secrets.compare_digest(
        row["csrf"], request.headers.get("x-csrf-token", "")
    ):
        raise HTTPException(403, "Session verification failed. Refresh this page.")
    return dict(row)


def admin(user=Depends(authenticate)):
    if user["role"] != "Administrator":
        raise HTTPException(403, "Administrator access required.")
    return user


def sign_in(data: Login, request: Request, response: Response):
    if request.headers.get("origin") and request.headers["origin"] != str(
        request.base_url
    ).rstrip("/"):
        raise HTTPException(403, "Origin rejected.")
    ip = request.client.host
    clock = time.time()
    with transaction() as db:
        db.execute("DELETE FROM failures WHERE since<?", (clock - 300,))
        fail = db.execute("SELECT hits FROM failures WHERE ip=?", (ip,)).fetchone()
        if fail and fail[0] >= 10:
            raise HTTPException(
                429, "Too many sign-in attempts. Retry after five minutes."
            )
        db.execute(
            "INSERT INTO failures VALUES(?,?,1) ON CONFLICT(ip) DO UPDATE SET hits=hits+1",
            (ip, clock),
        )
        user = db.execute("SELECT * FROM users WHERE name=?", (data.name,)).fetchone()
    stored = user["hash"] if user else "0" * 32 + "." + "0" * 128
    if not secrets.compare_digest(
        password_hash(data.password, stored.split(".")[0]), stored
    ):
        raise HTTPException(401, "Invalid account or password.")
    token, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
    with transaction() as db:
        db.execute("DELETE FROM failures WHERE ip=?", (ip,))
        db.execute("DELETE FROM sessions WHERE expires<=?", (clock,))
        db.execute(
            "INSERT INTO sessions VALUES(?,?,?,?)",
            (digest(token), user["id"], csrf, clock + 8 * 3600),
        )
        audit(db, "session.login", user["id"])
    response.set_cookie(
        "allsafe_session",
        token,
        httponly=True,
        samesite="strict",
        secure=os.getenv("ALLSAFE_OPS_HTTPS") == "1",
        max_age=8 * 3600,
    )
    return {"csrf": csrf}
