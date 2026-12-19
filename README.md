# BB Testing

A local-first workspace for professional, evidence-grounded vulnerability reports.

## Features
- AI-assisted report writing with strict evidence integrity rules.
- Researcher Voice Engine learns a reusable style guide from 1–8 reports you wrote.
- Style profile is stored locally in `.bb-testing-data/voice_profile.json`.
- Custom OpenAI-compatible API endpoint, model, and authentication configuration.
- Missing-information warnings and Markdown export.
- No target scanning, exploitation, or network probing.

## Run locally
Python 3.10+:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. Add your provider settings to `.env` and restart the server.

## Configure your AI API

For an OpenAI-compatible provider:

```env
BBT_API_BASE=https://api.openai.com/v1
BBT_API_PATH=/chat/completions
BBT_API_KEY=your_secret_key
BBT_MODEL=your_model_name
```

Or set the complete API call URL directly:

```env
BBT_API_URL=https://your-provider.example/v1/chat/completions
BBT_API_KEY=your_secret_key
BBT_MODEL=your_model_name
```

Optional custom auth header:

```env
BBT_API_KEY_HEADER=Authorization
BBT_API_KEY_PREFIX=Bearer
```

The default request is an OpenAI-compatible chat-completions JSON request. A provider that uses a different request or response schema may need a small adapter. Never put your real key in source code or commit your `.env` file.

## Researcher Voice Engine
1. Open the app and paste 1–8 reports that you personally wrote.
2. Separate multiple reports with a line containing `---`.
3. Click **Learn my writing style**.
4. The AI extracts tone, sentence rhythm, organization, technical detail level, and wording preferences.
5. The resulting style guide is saved locally and applied to future report drafts.
6. Use **Delete profile** to remove the local profile.

The examples are sent to the AI endpoint you configured when learning the profile. Avoid confidential reports or material containing credentials, personal data, or customer secrets.

## Evidence integrity
The voice profile controls style only. It must never supply vulnerability facts. Report generation uses the current finding as its factual source and must not invent assets, versions, reproduction steps, evidence, severity, exploitability, impact, or remediation. Review every generated report before submission.

## API routes
- `GET /api/health`
- `GET /api/voice-profile`
- `POST /api/voice-profile`
- `DELETE /api/voice-profile`
- `POST /api/report`
- `POST /api/report/download`

Use only for documenting security research you are authorized to perform.
