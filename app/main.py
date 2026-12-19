from __future__ import annotations

import json
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from .ai_writer import learn_voice_profile, write_with_ai
from .report import Finding, markdown_draft, validate_finding

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
load_dotenv(PROJECT_ROOT / ".env")
DATA_DIR = PROJECT_ROOT / ".bb-testing-data"
PROFILE_PATH = DATA_DIR / "voice_profile.json"

app = FastAPI(title="BB Testing", version="0.2.0")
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


class VoiceExamples(BaseModel):
    examples: list[str] = Field(min_length=1, max_length=8)


def load_voice_profile() -> str:
    if not PROFILE_PATH.exists():
        return ""
    try:
        data = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        return str(data.get("profile", "")).strip()
    except (OSError, ValueError, AttributeError):
        return ""


def save_voice_profile(profile: str) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROFILE_PATH.write_text(
        json.dumps({"profile": profile}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@app.get("/", response_class=HTMLResponse)
async def home() -> str:
    return (ROOT / "static" / "index.html").read_text(encoding="utf-8")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "version": "0.2.0"}


@app.get("/api/voice-profile")
async def get_voice_profile() -> dict[str, str | bool]:
    profile = load_voice_profile()
    return {"configured": bool(profile), "profile": profile}


@app.post("/api/voice-profile")
async def create_voice_profile(data: VoiceExamples) -> dict[str, str]:
    examples = [sample.strip() for sample in data.examples if sample.strip()]
    if not examples:
        raise HTTPException(status_code=422, detail="Add at least one non-empty report example.")
    if any(len(sample) > 30000 for sample in examples):
        raise HTTPException(status_code=413, detail="Each example must be 30,000 characters or fewer.")
    try:
        profile = await learn_voice_profile(examples)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Voice profile generation failed: {exc}") from exc
    if not profile:
        raise HTTPException(status_code=503, detail="Configure BBT_API_KEY and BBT_MODEL before learning a voice profile.")
    save_voice_profile(profile)
    return {"status": "saved", "profile": profile}


@app.delete("/api/voice-profile")
async def delete_voice_profile() -> dict[str, str]:
    if PROFILE_PATH.exists():
        PROFILE_PATH.unlink()
    return {"status": "deleted"}


@app.post("/api/report")
async def create_report(data: FindingInput) -> dict:
    finding = Finding.from_dict(data.model_dump())
    warnings = validate_finding(finding)
    try:
        ai_report = await write_with_ai(finding, load_voice_profile())
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI provider request failed: {exc}") from exc
    return {"report": ai_report or markdown_draft(finding),
            "mode": "ai" if ai_report else "local-template", "warnings": warnings,
            "voice_profile": bool(load_voice_profile())}


@app.post("/api/report/download", response_class=PlainTextResponse)
async def download_report(data: FindingInput) -> PlainTextResponse:
    finding = Finding.from_dict(data.model_dump())
    report = await write_with_ai(finding, load_voice_profile())
    return PlainTextResponse(
        report or markdown_draft(finding),
        headers={"Content-Disposition": 'attachment; filename="security-report.md"'},
        media_type="text/markdown; charset=utf-8",
    )
