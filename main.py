import os, sqlite3, tempfile
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import anthropic

MAX_BYTES = 25 * 1024 * 1024
MAX_ROWS = 50_000
MODEL = os.getenv("CLAUDE_MODEL", "claude-sonnet-5-5")

app = FastAPI(title="Data Portal")
client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment


@app.post("/api/sqlite")
async def read_sqlite(file: UploadFile):
    data = await file.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File too large (25 MB max)")
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        tmp.write(data)
    try:
        con = sqlite3.connect(f"file:{tmp.name}?mode=ro", uri=True)
        con.row_factory = sqlite3.Row
        names = [r[0] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
        tables = {}
        for n in names:
            q = 'SELECT * FROM "%s" LIMIT %d' % (n.replace('"', '""'), MAX_ROWS)
            tables[n] = [{k: (v if not isinstance(v, bytes) else None) for k, v in dict(r).items()}
                         for r in con.execute(q)]
        con.close()
        return {"tables": tables}
    except sqlite3.Error:
        raise HTTPException(400, "Not a valid SQLite database")
    finally:
        os.unlink(tmp.name)


class InsightIn(BaseModel):
    columns: list[dict]
    charts: list[dict]
    summary: str


SYSTEM = (
    "You are a senior data analyst. Using ONLY the profile and chart findings provided, "
    "write a clear commentary of 4 to 6 sentences in plain English: the main trend, the most "
    "important comparison, any data-quality issue, and one suggested next step. "
    "Do not invent numbers that are not in the input."
)


@app.post("/api/insight")
def insight(body: InsightIn):
    payload = (f"Summary: {body.summary}\nColumns: {body.columns[:40]}\n"
               f"Charts: {body.charts[:8]}")
    try:
        msg = client.messages.create(
            model=MODEL, max_tokens=500, system=SYSTEM,
            messages=[{"role": "user", "content": payload}])
        return {"comment": msg.content[0].text}
    except Exception:
        raise HTTPException(502, "AI service unavailable")


app.mount("/", StaticFiles(directory="static", html=True), name="static")
