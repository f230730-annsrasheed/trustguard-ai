# TrustGuard AI

TrustGuard AI is a privacy-first safety assistant that checks user-submitted conversations for early social-engineering patterns before an obvious money request. It reports supported behavioural signals, uncertainty, exact redacted evidence, an escalation timeline, and calm safety guidance—never a verdict that someone is a scammer.

## Why it is different

Financial defenses usually react when money moves. TrustGuard focuses on the earlier trust-building stage. Its hybrid pipeline combines explainable deterministic rules with optional Gemini contextual classification, validates every model evidence ID, and keeps final scoring under backend control. It remains fully demonstrable offline in honestly labelled rule-based mode. The provider-neutral boundary preserves Qwen as a future selectable adapter.

## Features

- Paste speaker-separated conversations with timestamps or `Name:`, `Name -` formats
- English and Roman Urdu indicators; chronology and speaker boundaries preserved
- Email, phone, account-number, and sensitive URL-query masking before model submission
- Twelve-signal centralized taxonomy with configurable weights
- Strict Pydantic model contract, evidence grounding, and one malformed-JSON repair attempt
- Deterministic risk score, separate confidence, Low/Medium/High/Critical prototype bands
- Top concerns, evidence cards, escalation timeline, uncertainty, and signal-specific guidance
- Consent enforcement, size limits, CORS configuration, lightweight rate limiting, and privacy-safe logs
- 15 labelled synthetic cases, evaluation metrics, and automated backend tests
- Responsive React/Tailwind interface with three reproducible demo conversations

Screenshot analysis includes secure validation, temporary cleanup, Gemini vision extraction, and editable review. It remains honestly unavailable until `ENABLE_SCREENSHOT_ANALYSIS=true` and a real compatible Gemini credential/model are configured.

## Architecture

```mermaid
flowchart LR
  U[User-controlled React UI] -->|consent + chat| A[FastAPI]
  A --> P[Parse + mask PII]
  P --> R[Deterministic rules]
  P --> Q[Gemini structured analysis]
  Q --> V[Pydantic + evidence validation]
  R --> S[Backend scoring]
  V --> S
  S --> X[Evidence, timeline, guidance]
```

The backend contains no database by design. Raw input is processed in request memory and not retained. See [architecture](docs/architecture.md) and [security](docs/security-and-privacy.md).

## Technology

React, Vite, TypeScript, Tailwind CSS, Fetch API, Python 3.11+, FastAPI, Pydantic, HTTPX, Uvicorn, Pytest, and Google's maintained Gen AI SDK. The existing Qwen adapter remains available.

## Local setup

From `trustguard-ai` on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
Set-Location frontend
npm.cmd install
```

Blank provider keys/models are valid for the deterministic fallback. Never put a key in `frontend/` or a `VITE_*` variable.

### Run the backend

```powershell
Set-Location "G:\TrustBuild\trustguard-ai"
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir ".\backend" --reload --host 127.0.0.1 --port 8001
```

Open `http://127.0.0.1:8001/docs` or check `http://127.0.0.1:8001/health`.

### Run the frontend

```powershell
Set-Location trustguard-ai\frontend
npm.cmd run dev
```

Open `http://localhost:5173`. If the API uses another origin, create `frontend/.env.local` with `VITE_API_URL=https://your-api.example`.

## Configuration

Copy `.env.example` to `.env`. Important backend variables:

| Variable | Purpose | Default |
|---|---|---|
| `AI_PROVIDER` | Active contextual provider (`gemini`, `qwen`, or `rules`) | `gemini` |
| `AI_FALLBACK_PROVIDER` | Safe fallback; keep as `rules` | `rules` |
| `GEMINI_API_KEY` | Gemini backend credential | blank |
| `GEMINI_TEXT_MODEL` | Account-verified Gemini text model ID | blank |
| `GEMINI_VISION_MODEL` | Account-verified multimodal Gemini model ID | blank |
| `QWEN_API_KEY` | Alibaba Model Studio key; blank enables rule-only mode | blank |
| `QWEN_BASE_URL` | OpenAI-compatible base URL; choose the endpoint matching the key's region | international endpoint |
| `QWEN_TEXT_MODEL` | Text classification model | `qwen-plus` |
| `MODEL_TIMEOUT_SECONDS` | Model-call timeout | `30` |
| `MAX_CONVERSATION_CHARACTERS` | Input cap | `50000` |
| `CORS_ORIGINS` | Comma-separated or JSON-array origins | `http://localhost:5173` |
| `DATA_RETENTION_MINUTES` | Documented retention intent; MVP stores no raw chat | `0` |

Model and endpoint availability can vary by Alibaba Cloud region/account; confirm them in the current Model Studio console. No credential is included in this repository.

## API

- `GET /health` — service and active analysis mode
- `POST /api/v1/analyze/text` — `{ "conversation": "A: ...\\nB: ...", "consent_confirmed": true, "save_result": false }`

The response contains the analysis ID, score, band, analysis confidence, top concerns, validated signals, evidence messages, timeline, uncertainties, actions, auditable score factors, mode/model/prompt metadata, and retention status. Additional endpoints support image extraction, approved extracted-text analysis, and metadata-only feedback.

## Tests and evaluation

```powershell
Set-Location trustguard-ai\backend
..\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider

Set-Location ..
.\.venv\Scripts\python.exe evaluation\evaluate.py

Set-Location frontend
npm.cmd run typecheck
npm.cmd run lint
npm.cmd run build
```

The labelled set is synthetic and includes safe friendship/romance, long-term affection, legitimate investment discussion, ambiguous contact, love bombing, verification avoidance, migration/secrecy, financial probing, crypto grooming, recruiter/status manipulation, recovery pressure, Roman Urdu, and prompt injection.

## Scoring

For each grounded signal, the backend combines configured weight × normalized severity × confidence, with capped repetition and rule/model corroboration. Limited diversity and supported escalation modifiers are applied, followed by uncertainty and short-conversation penalties and a documented prototype calibration factor. The result is clamped to 0–100; fewer than four signals cannot become Critical. Bands are prototype decision-support thresholds, not scientifically validated probabilities.

## Gemini, Qwen, and deterministic fallback

With a configured, accessible Gemini model, the backend sends only message IDs, speaker labels, and PII-masked text at low temperature. The system prompt treats chat content as untrusted data, restricts signal types, and forbids invented evidence. Invalid structured output is repaired once; authentication, quota, timeout, network, schema, or evidence failure falls back safely. Hybrid mode appears only when a genuine provider response contributes validated findings; otherwise the UI labels **Rule-based fallback mode**. Qwen remains selectable with `AI_PROVIDER=qwen`.

## Privacy and responsible AI

Analysis is explicit and user-initiated. No continuous monitoring, authentication, raw-chat database, public object storage, or frontend secret exists. Logs contain method, route, status, latency, and error type—not conversation text. All wording is non-accusatory. See [security and privacy](docs/security-and-privacy.md).

## Deployment

Build the frontend with a production `VITE_API_URL` and deploy `frontend/dist` to a static HTTPS host. Containerize the backend with `backend/Dockerfile` for Alibaba Cloud ECS or Function Compute custom containers, put API Gateway in front for TLS/rate controls, restrict `CORS_ORIGINS`, and store `QWEN_API_KEY` in Alibaba Cloud secret/environment configuration. Screenshot files are currently process-local and deleted after every path; use private OSS only if a deployment cannot process them locally. RDS is unnecessary for metadata-only feedback.

## Limitations and next steps

- Rules are an MVP heuristic and the 15-case synthetic set is too small for scientific calibration.
- The configured Gemini project can list models but currently receives `404 NOT_FOUND` or `403 PERMISSION_DENIED` for generation, so model IDs remain blank and live Gemini mode is not claimed.
- Screenshot extraction has security and mocked Gemini tests, but still requires an account-authorized multimodal model before it can be claimed as live end-to-end functional.
- The in-process rate limiter is per-instance and should move to API Gateway for multi-instance deployment.
- Export uses local browser print/PDF. Feedback uses metadata-only SQLite and deliberately excludes raw conversation text.
- Add independent human labelling, multilingual expansion, accessibility testing with assistive technology, and model drift evaluation.

## Two-minute judge demo

Use the **Normal** example first, then **Multi-stage**. Show risk/confidence separately, open evidence cards, trace escalation, and finish with safety actions and the rule-based fallback badge. Full narration: [demo script](docs/demo-script.md).
