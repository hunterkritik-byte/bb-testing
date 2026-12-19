# BB Testing

A local-first security finding workspace focused on evidence-grounded, professional vulnerability reports.

## Features
- Turns researcher notes into a structured Markdown report.
- Optional AI-assisted rewriting through an OpenAI-compatible chat-completions API.
- Flags missing information instead of fabricating it.
- Copy and download Markdown reports.
- No target scanning, exploitation, or network probing.

## Run locally
Python 3.10+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000.

## Optional AI configuration
Set these environment variables before starting the server:

```bash
BBT_API_BASE=https://api.openai.com/v1
BBT_API_KEY=your_api_key
BBT_MODEL=your-chat-model
```

The app sends the finding details you submit to the configured provider. Do not submit credentials, private keys, personal data, or customer secrets. Without AI configuration, it generates a structured local draft.

## Evidence integrity
The report writer must not invent affected assets, versions, commands, reproduction steps, evidence, severity, exploitability, impact, or remediation. Missing details are marked as not provided and surfaced for confirmation.

## Responsible use
Use this project only to document security research you are authorized to perform. It is a report-writing assistant, not an exploitation or scanning tool.

## Layout
- `app/main.py`: FastAPI application and API routes
- `app/report.py`: finding model, Markdown structure, validation
- `app/ai_writer.py`: optional AI writing adapter and integrity rules
- `app/static/`: browser UI
- `tests/`: report validation tests

## Roadmap
1. Researcher voice profiles from user-provided examples.
2. Program-specific templates for HackerOne, Bugcrowd, and Google VRP.
3. Local findings library and evidence attachments.
4. Consistency checks for claims, reproduction, and impact.
5. Export profiles and report history.
