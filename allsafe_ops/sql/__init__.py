"""Private SQL study records. Never execute submitted SQL on the server."""

import json
import re
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from ..db import now, rows, transaction
from ..security import Input, authenticate

Learner = Annotated[dict, Depends(authenticate)]
router = APIRouter(prefix="/api/adops")


class Note(Input):
    value: str = Field(max_length=80000)


@router.get("")
def read(user: Learner):
    with transaction() as db:
        return {
            r["item"]: json.loads(r["value"])
            for r in rows(
                db, "SELECT item,value FROM sql_practice WHERE uid=?", (user["id"],)
            )
        }


@router.put("/{item}")
def save(item: str, data: Note, user: Learner):
    if not re.fullmatch(
        r"(?:resume|bookmarks|history|saved|mock|reviews|notes|writes|scale|editor|ticket\d{1,3}|quiz\d{1,2}|task\d{1,3}|clock[1-7])",
        item,
    ):
        raise HTTPException(422, "Unknown study record.")
    try:
        json.loads(data.value)
    except (ValueError, RecursionError):
        raise HTTPException(422, "Invalid study record.")
    with transaction() as db:
        db.execute(
            "INSERT OR REPLACE INTO sql_practice VALUES(?,?,?,?)",
            (user["id"], item, data.value, now()),
        )
    return {"saved": True}
