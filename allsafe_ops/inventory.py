"""Private inventories. Imported files are data, never targets for discovery."""

import csv
import io
import json
from graphlib import CycleError, TopologicalSorter
from typing import Annotated, Literal, get_args

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field, TypeAdapter, ValidationError

from .db import transaction
from .security import Input, authenticate

router = APIRouter(prefix="/api/inventory")
Kind = Literal[
    "Host",
    "Router",
    "Switch",
    "NIC",
    "Bridge",
    "VLAN",
    "Storage",
    "VM",
    "Container",
    "Service",
    "Client",
    "Other",
]


class Asset(Input):
    id: str = Field(pattern=r"^[a-zA-Z0-9][a-zA-Z0-9_.-]{0,39}$")
    name: str = Field(min_length=1, max_length=80)
    kind: Kind
    address: str = Field(default="", max_length=120)
    notes: str = Field(default="", max_length=500)
    # Required dependencies form a DAG. Physical links are undirected.
    needs: list[str] = Field(default_factory=list, max_length=20)
    links: list[str] = Field(default_factory=list, max_length=119)


class Inventory(Input):
    revision: int = Field(ge=0, strict=True)
    items: list[Asset] = Field(max_length=120)


class Upload(Input):
    format: Literal["csv", "json"]
    content: str = Field(max_length=1_500_000)


def invalid(detail):
    raise HTTPException(422, detail)


def verify(items):
    keys = {a.id for a in items}
    if len(items) != len(keys):
        invalid("Each asset ID must be unique.")
    for a in items:
        if not a.name.strip() or any(
            "\x00" in field for field in [a.name, a.address, a.notes]
        ):
            invalid(f"Check the text fields on {a.id}.")
        for refs in (a.needs, a.links):
            if a.id in refs or len(set(refs)) != len(refs):
                invalid(f"Remove repeated or self references on {a.id}.")
            if not set(refs) <= keys:
                invalid(
                    f"{a.id} references an unknown ID. Add the missing asset first."
                )
    try:
        list(TopologicalSorter({a.id: a.needs for a in items}).static_order())
    except CycleError as exc:
        invalid(
            "Circular requirement: "
            + " → ".join(exc.args[1])
            + ". Use physical links for cabling."
        )


@router.post("/preview")
def preview(data: Upload, user: Annotated[dict, Depends(authenticate)]):
    text = data.content.lstrip("\ufeff")
    try:
        if data.format == "csv":
            reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
            fields = reader.fieldnames or []
            if not {"id", "name", "kind"} <= set(fields) or len(set(fields)) != len(
                fields
            ):
                invalid("CSV needs unique headers including id, name and kind.")
            records = []
            for row in reader:
                if len(records) >= 120 or None in row or None in row.values():
                    invalid(f"Check row {reader.line_num}. Import up to 120 assets.")
                for k in ("needs", "links"):
                    row[k] = [x.strip() for x in row.get(k, "").split(";") if x.strip()]
                records.append(row)
        else:
            records = json.loads(text)
        if not isinstance(records, list) or not 1 <= len(records) <= 120:
            invalid("Import a list of 1 to 120 assets.")
        items = TypeAdapter(list[Asset]).validate_python(records)
    except ValidationError as exc:
        error = exc.errors()[0]
        index, *at = error["loc"]
        invalid(f"Check asset {index + 1}, field {at[0] if at else 'record'}.")
    except (ValueError, csv.Error, RecursionError):
        invalid("Check the file syntax and format.")
    verify(items)
    return items


@router.get("")
def inventory(user: Annotated[dict, Depends(authenticate)]):
    with transaction() as db:
        row = db.execute(
            "SELECT revision,items FROM inventories WHERE uid=?", (user["id"],)
        ).fetchone()
    return {
        "revision": row[0] if row else 0,
        "items": json.loads(row[1]) if row else [],
        "kinds": get_args(Kind),
    }


@router.put("")
def save(data: Inventory, user: Annotated[dict, Depends(authenticate)]):
    verify(data.items)
    with transaction() as db:
        uid = user["id"]
        row = db.execute(
            "SELECT revision FROM inventories WHERE uid=?", (uid,)
        ).fetchone()
        if data.revision != (row[0] if row else 0):
            raise HTTPException(
                409, "Inventory changed in another tab. Reload before editing."
            )
        db.execute(
            """INSERT INTO inventories VALUES(?,?,?) ON CONFLICT(uid) DO UPDATE
            SET revision=excluded.revision,items=excluded.items""",
            (uid, data.revision + 1, json.dumps([a.model_dump() for a in data.items])),
        )
    return {"revision": data.revision + 1}
