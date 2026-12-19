from __future__ import annotations

from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .ai_writer import write_with_ai
from .report import Finding, markdown_draft, validate_finding

ROOT = Path(__file__).resolve().parent
app = FastAPI(title="BB Testing", version="0.1.0")
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


class FindingInput(BaseModel):
    title: str = Field(default="", max_length=300)
    target: str = Field(default="", max_length=2000)
    summary: str = Field(default="", max_length=10000)
    weakness: str = Field(default="", max_length=10000)
    preconditions: str = Field(default="", max_length=10000)
    steps: str = Field(default="", max_length=20000)
    observed: str = Field(default="", max_length=10000)
    expected: str = Field(default="", max_length=10000)
    impact: str = Field(default="", max_length=10000)
    evidence: str = Field(default="", max_length=20000)
    suggested_fix: str = Field(default="", max_length=10000)


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": "0.1.0"}


@app.post("/api/report")
async def create_report(data: FindingInput) -> dict:
    finding = Finding.from_dict(data.model_dump())
    warnings = validate_finding(finding)
    try:
        ai_report = await write_with_ai(finding)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI provider request failed: {exc}") from exc
    return {"report": ai_report or markdown_draft(finding),
            "mode": "ai" if ai_report else "local-template", "warnings": warnings}


@app.post("/api/report/download", response_class=PlainTextResponse)
async def download_report(data: FindingInput) -> PlainTextResponse:
    finding = Finding.from_dict(data.model_dump())
    report = await write_with_ai(finding)
    return PlainTextResponse(
        report or markdown_draft(finding),
        headers={"Content-Disposition": 'attachment; filename="security-report.md"'},
        media_type="text/markdown; charset=utf-8",
    )
