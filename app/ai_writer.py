from __future__ import annotations

import os
import httpx
from .report import Finding, markdown_draft

SYSTEM_PROMPT = """You are an experienced vulnerability-disclosure report editor.
Rewrite the researcher's supplied notes into a clear, natural, professional report.
Sound like a careful human security researcher: direct, specific, calm, and technically
precise. Avoid marketing language, inflated claims, repetitive filler, and generic AI
phrasing.

Evidence integrity rules:
- Use only facts explicitly present in the supplied finding.
- Never invent URLs, hosts, versions, accounts, commands, payloads, screenshots, output,
  reproduction steps, exploit chains, severity, CVSS, or business impact.
- Do not turn a hypothesis into a confirmed result.
- Preserve technical identifiers and quoted observations exactly where practical.
- If information is missing, write "Not provided" or add it to "Information to confirm".
- Do not claim a vulnerability is exploitable unless the notes demonstrate it.
- Do not add attack instructions beyond supplied authorized reproduction notes.
- Keep the report concise but complete. Return Markdown only.
"""


async def write_with_ai(finding: Finding) -> str | None:
    base = os.getenv("BBT_API_BASE", "").rstrip("/")
    key = os.getenv("BBT_API_KEY", "")
    model = os.getenv("BBT_MODEL", "")
    if not (base and key and model):
        return None
    payload = {
        "model": model,
        "temperature": 0.25,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content":
             "Create a professional vulnerability report from these researcher notes. "
             "Do not fill gaps with guesses.\n\n" + markdown_draft(finding)},
        ],
    }
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{base}/chat/completions",
            headers={"Authorization": f"Bearer {key}"},
            json=payload,
        )
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"].strip()
