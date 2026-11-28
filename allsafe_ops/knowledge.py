"""Article access, revision history, attachments and operator-approved reports."""

import difflib
import io
import re
import uuid
from pathlib import PurePath
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import Field
from PIL import Image, UnidentifiedImageError

from .db import audit, identifier, now, rows, transaction
from .events import emit
from .security import Input, authenticate

router = APIRouter(prefix="/api")
KINDS = [
    "Linux concept",
    "Command reference",
    "Troubleshooting note",
    "Standard operating procedure",
    "Runbook",
    "Knowledge base article",
    "Incident report",
    "Root cause analysis",
    "Change record",
    "Lessons learned",
    "Personal note",
    "Assessment record",
]
SECTIONS = {
    "Incident report": [
        "Impact",
        "Observations",
        "Actions",
        "Verification",
        "Resolution",
    ],
    "Root cause analysis": [
        "Impact",
        "Timeline",
        "Contributing factors",
        "Supporting evidence",
        "Follow-up",
    ],
    "Runbook": [
        "Symptoms",
        "Prerequisites",
        "Investigation",
        "Recovery",
        "Verification",
    ],
    "Standard operating procedure": [
        "Purpose",
        "Preconditions",
        "Procedure",
        "Rollback",
        "Verification",
    ],
    "Change record": ["Scope", "Prechecks", "Implementation", "Postchecks", "Rollback"],
    "Lessons learned": ["Context", "Observation", "Lesson", "Next action"],
    "Assessment record": ["Objective", "Evidence", "Results", "Further practice"],
    "Command reference": ["Purpose", "Syntax", "Example", "Verification"],
}
VISIBLE = """(a.uid=:uid OR (a.status='Published' AND (a.run IS NULL OR EXISTS(
 SELECT 1 FROM attempts att JOIN runs own ON own.id=att.run JOIN runs src ON src.id=a.run
 WHERE own.uid=:uid AND own.scenario=src.scenario AND att.score=100))))"""


class Article(Input):
    title: str = Field(min_length=1, max_length=160)
    kind: str = Field(max_length=40)
    body: str = Field(max_length=200000)
    category: str = Field(default="Linux / Fundamentals", max_length=100)
    tags: str = Field(default="", max_length=300)
    version: int = Field(default=0, ge=0)


def get_article(db, key, user, edit=False):
    row = db.execute(
        "SELECT a.* FROM articles a WHERE a.id=:key AND " + VISIBLE,
        {"key": key, "uid": user["id"]},
    ).fetchone()
    if not row or edit and row["uid"] != user["id"]:
        raise HTTPException(404, "Article not found.")
    return dict(row)


def revision(db, key, uid):
    db.execute(
        """INSERT INTO revisions(article,version,at,uid,title,body,category,tags,kind,status)
                  SELECT id,version,updated,?,title,body,category,tags,kind,status FROM articles WHERE id=?""",
        (uid, key),
    )
    body = db.execute("SELECT body FROM articles WHERE id=?", (key,)).fetchone()[0]
    db.execute("DELETE FROM article_links WHERE src=?", (key,))
    for dst in set(re.findall(r"\[\[((?:KB|SOP|RCA)-\d{4}-\d{4,})\]\]", body)):
        db.execute("INSERT INTO article_links VALUES(?,?)", (key, dst))


def create_article(db, uid, data, run=None):
    if not data.title.strip() or data.kind not in KINDS:
        raise HTTPException(422, "Unknown article type.")
    key = identifier(
        db,
        {"Standard operating procedure": "SOP", "Root cause analysis": "RCA"}.get(
            data.kind, "KB"
        ),
    )
    db.execute(
        "INSERT INTO articles VALUES(?,?,?,?,?,?,?,'Draft',1,?,?)",
        (
            key,
            uid,
            data.kind,
            data.title,
            data.body,
            data.category,
            data.tags,
            now(),
            run,
        ),
    )
    revision(db, key, uid)
    return key


def generate_report(db, run, ticket, spec, results):
    # A second successful assessment gets a new draft, preserving prior authored revisions.
    fields = [
        ("Investigation", ticket["notes"]),
        ("Recorded commands", ticket["commands"]),
        ("Approved evidence", ticket["evidence"]),
        ("Validation", "\n".join("- " + x["label"] for x in results if x["passed"])),
        ("Resolution", ticket["summary"]),
    ]
    body = (
        f"# {ticket['id']} · {spec['title']}\n\nScenario `{spec['id']}`\n\n"
        + "\n\n".join(
            "## " + label + "\n" + (v.strip() or "Awaiting analyst input.")
            for label, v in fields
        )
        + "\n\n## Root cause\nAwaiting analyst confirmation."
    )
    key = create_article(
        db,
        run["uid"],
        Article(
            title=ticket["id"] + " · " + spec["title"],
            body=body,
            kind={"CHG": "Change record", "INC": "Incident report"}.get(
                ticket["id"].split("-")[0], "Assessment record"
            ),
            tags=", ".join(spec["competencies"]),
            category="Infrastructure Operations / Reports",
        ),
        run["id"],
    )
    emit(db, "documentation.draft_ready", key)


@router.get("/knowledge")
def knowledge(q: str = "", user=Depends(authenticate)):
    with transaction() as db:
        params = {"uid": user["id"]}
        clause = ""
        words = re.findall(r"\w+", q[:200])
        if words:
            params["query"] = " AND ".join('"' + w + '"*' for w in words[:12])
            clause = " AND a.id IN(SELECT id FROM article_search WHERE article_search MATCH :query)"
        items = rows(
            db,
            "SELECT a.id,a.title,a.kind,a.category,a.tags,a.status,a.updated,a.run,m.favorite,m.viewed FROM articles a LEFT JOIN marks m ON m.article=a.id AND m.uid=:uid WHERE "
            + VISIBLE
            + clause
            + " ORDER BY a.updated DESC,a.rowid DESC",
            params,
        )
    return {
        "articles": items,
        "kinds": KINDS,
        "templates": {
            k: "# "
            + k
            + "\n\nTicket / scenario / competencies\n\n"
            + "\n\n".join("## " + h + "\n" for h in v)
            for k, v in SECTIONS.items()
        },
    }


@router.post("/knowledge", status_code=201)
def new(data: Article, user=Depends(authenticate)):
    with transaction() as db:
        return {"id": create_article(db, user["id"], data)}


@router.get("/knowledge/{key}")
def detail(key: str, user=Depends(authenticate)):
    with transaction() as db:
        item = get_article(db, key, user)
        params = {"uid": user["id"], "key": key, "category": item["category"]}
        db.execute(
            "INSERT INTO marks(uid,article,viewed) VALUES(?,?,?) ON CONFLICT(uid,article) DO UPDATE SET viewed=excluded.viewed",
            (user["id"], key, now()),
        )
        common = "SELECT a.id,a.title FROM articles a WHERE " + VISIBLE
        return dict(
            item,
            backlinks=rows(
                db,
                common + " AND a.id IN(SELECT src FROM article_links WHERE dst=:key)",
                params,
            ),
            related=rows(
                db,
                common
                + " AND a.id!=:key AND category=:category ORDER BY updated DESC LIMIT 5",
                params,
            ),
            revisions=rows(
                db,
                "SELECT version,at,status FROM revisions WHERE article=? ORDER BY version DESC",
                (key,),
            )
            if item["uid"] == user["id"]
            else [],
            files=rows(
                db,
                "SELECT id,name,mime,length(content) AS size FROM files WHERE article=?",
                (key,),
            ),
            can_edit=item["uid"] == user["id"],
        )


@router.put("/knowledge/{key}")
def save(key: str, data: Article, user=Depends(authenticate)):
    with transaction() as db:
        item = get_article(db, key, user, True)
        if data.kind not in KINDS or item["version"] != data.version:
            raise HTTPException(
                409, "Article type or revision conflict. Reload the latest revision."
            )
        db.execute(
            "UPDATE articles SET title=?,body=?,kind=?,category=?,tags=?,status='Draft',version=version+1,updated=? WHERE id=?",
            (data.title, data.body, data.kind, data.category, data.tags, now(), key),
        )
        revision(db, key, user["id"])
    return {"version": data.version + 1}


@router.post("/knowledge/{key}/publish")
def publish(key: str, version: int, user=Depends(authenticate)):
    with transaction() as db:
        item = get_article(db, key, user, True)
        if version != item["version"] or not item["body"].strip():
            raise HTTPException(
                409, "Review the current nonempty draft before publishing."
            )
        db.execute(
            "UPDATE articles SET status='Published',version=version+1,updated=? WHERE id=?",
            (now(), key),
        )
        revision(db, key, user["id"])
        audit(db, "article.published", user["id"], item["run"], key)
    return {"id": key}


@router.delete("/knowledge/{key}")
def delete(key: str, user=Depends(authenticate)):
    with transaction() as db:
        a = get_article(db, key, user, True)
        if a["run"]:
            raise HTTPException(409, "Linked assessment documentation is retained.")
        db.execute("DELETE FROM articles WHERE id=?", (key,))
    return {"deleted": True}


@router.post("/knowledge/{key}/favorite")
def favorite(key: str, user=Depends(authenticate)):
    with transaction() as db:
        get_article(db, key, user)
        db.execute(
            "INSERT INTO marks(uid,article,favorite) VALUES(?,?,1) ON CONFLICT(uid,article) DO UPDATE SET favorite=1-favorite",
            (user["id"], key),
        )
    return {"id": key}


@router.get("/knowledge/{key}/versions/{version}")
def compare(key: str, version: int, user=Depends(authenticate)):
    with transaction() as db:
        a = get_article(db, key, user, True)
        old = db.execute(
            "SELECT * FROM revisions WHERE article=? AND version=?", (key, version)
        ).fetchone()
        if not old:
            raise HTTPException(404, "Revision not found.")
        return {
            "diff": "\n".join(
                difflib.unified_diff(
                    old["body"].splitlines(),
                    a["body"].splitlines(),
                    fromfile=f"rev {version}",
                    tofile=f"rev {a['version']}",
                    lineterm="",
                )
            ),
            "revision": dict(old),
        }


@router.post("/knowledge/{key}/restore/{version}")
def restore(key: str, version: int, current: int, user=Depends(authenticate)):
    old = compare(key, version, user)["revision"]
    return save(
        key,
        Article(
            **{k: old[k] for k in ("title", "body", "kind", "tags", "category")},
            version=current,
        ),
        user,
    )


@router.get("/knowledge/{key}/export")
def export_article(key: str, user=Depends(authenticate)):
    with transaction() as db:
        a = get_article(db, key, user)
    return Response(
        a["body"],
        media_type="text/markdown",
        headers={"Content-Disposition": f'attachment; filename="{key}.md"'},
    )


@router.post("/knowledge/{key}/files")
async def upload(key: str, request: Request, name: str, user=Depends(authenticate)):
    if (
        len(name) > 96
        or PurePath(name).name != name
        or re.search(r"[\\/\x00-\x1f:\x7f]", name)
    ):
        raise HTTPException(422, "Invalid filename.")
    with transaction() as db:
        get_article(db, key, user, True)
    data = bytearray()
    async for piece in request.stream():
        if len(piece) + len(data) > 2_000_000:
            raise HTTPException(413, "Attachment limit is 2 MB.")
        data.extend(piece)
    suffix = PurePath(name).suffix.lower()
    if suffix in (".png", ".jpg", ".jpeg"):
        try:
            with Image.open(io.BytesIO(data), formats=["JPEG", "PNG"]) as pic:
                if pic.width * pic.height > 4_000_000:
                    raise ValueError()
                out = io.BytesIO()
                pic.convert("RGB").save(out, format="PNG")
                data = out.getvalue()
                if len(data) > 4_000_000:
                    raise ValueError()
            mime = "image/png"
        except (
            ValueError,
            UnidentifiedImageError,
            OSError,
            Image.DecompressionBombError,
        ):
            raise HTTPException(422, "Invalid or oversized image.")
    elif suffix in (".txt", ".log", ".md", ".csv"):
        try:
            data.decode("utf-8")
        except UnicodeError:
            raise HTTPException(422, "Use UTF-8 text.")
        mime = "text/plain"
    else:
        raise HTTPException(422, "Use PNG, JPEG, TXT, LOG, MD or CSV.")
    fid = str(uuid.uuid4())
    with transaction() as db:
        get_article(db, key, user, True)
        if (
            db.execute("SELECT count(*) FROM files WHERE article=?", (key,)).fetchone()[
                0
            ]
            >= 24
        ):
            raise HTTPException(409, "This article has 24 attachments.")
        db.execute(
            "INSERT INTO files VALUES(?,?,?,?,?)", (fid, key, name, mime, bytes(data))
        )
    return {"id": fid, "url": "/api/files/" + fid}


@router.get("/files/{fid}")
def download(fid: str, user=Depends(authenticate)):
    with transaction() as db:
        f = db.execute("SELECT * FROM files WHERE id=?", (fid,)).fetchone()
        if not f:
            raise HTTPException(404, "Attachment not found.")
        get_article(db, f["article"], user)
        mode = "inline" if f["mime"] == "image/png" else "attachment"
        return Response(
            f["content"],
            media_type=f["mime"],
            headers={
                "Content-Disposition": f"{mode}; filename*=UTF-8''"
                + quote(f["name"], safe="")
            },
        )


@router.delete("/files/{fid}")
def remove_file(fid: str, user=Depends(authenticate)):
    with transaction() as db:
        f = db.execute("SELECT article FROM files WHERE id=?", (fid,)).fetchone()
        if not f:
            raise HTTPException(404, "Attachment not found.")
        get_article(db, f[0], user, True)
        db.execute("DELETE FROM files WHERE id=?", (fid,))
    return {"deleted": True}
