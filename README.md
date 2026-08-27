# TrustGuard AI

### AI-Powered Conversational Scam & Risk Detection System

## 🎥 Demo

[▶️ Watch the Project Demo](YOUR_DEMO_VIDEO_LINK_HERE)

## 📌 Overview

TrustGuard AI is a privacy-first safety-analysis tool for identifying potential scam, manipulation, and suspicious behavioral signals in user-submitted conversations or screenshots. It combines Generative AI for contextual understanding with deterministic backend rules and scoring for explainable, controlled results.

TrustGuard is decision support, not a guaranteed scam detector or fraud verdict.

## 🚀 Key Features

- Conversation risk analysis with speaker-aware message parsing
- Gemini-powered contextual analysis for supported behavioral signals
- Multimodal screenshot analysis with real extracted text and uncertainty reporting
- Deterministic backend risk scoring with Low, Medium, High, and Critical bands
- Rule-based fallback when Gemini is unavailable or returns an unusable result
- Evidence validation so findings remain grounded in supplied messages
- PII masking and privacy-focused, user-initiated processing
- PDF/print-ready safety reports, timelines, and recommended actions

## 🧠 How It Works

```text
Conversation / Screenshot
        ↓
Input Processing
        ↓
PII Handling
        ↓
Gemini AI Analysis
        ↓
Evidence Validation
        ↓
Deterministic Rule Engine
        ↓
Final Risk Calculation
        ↓
Safety Report
```

Gemini detects contextual behavioral signals and understands conversation or screenshot content. It does **not** determine the final risk score, risk band, or score modifiers. The backend remains authoritative for evidence validation, deterministic rules, final risk calculation, and the resulting safety report.

## 🛠️ Tech Stack

### Backend

Python, FastAPI, REST API, Google Gemini API, Google GenAI SDK

### Frontend

React, TypeScript, Vite, Tailwind CSS

### AI / Security

Generative AI, LLM, Multimodal AI, NLP, Computer Vision, Cybersecurity, PII Protection, Rule-Based Risk Detection, Deterministic Scoring, Evidence Validation

## 📂 Project Structure

```text
trustguard-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── prompts/
│   │   ├── schemas/
│   │   └── services/
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── services/
│   │   └── types/
│   ├── package.json
│   └── vite.config.ts
├── docs/
├── evaluation/
├── .env.example
├── .gitignore
├── render.yaml
└── README.md
```

## ⚙️ Local Setup

From the project root in Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Copy-Item .env.example .env
Set-Location frontend
npm.cmd install
```

Configure the backend Gemini variables in `.env` when using Gemini:

```dotenv
GEMINI_API_KEY=
AI_PROVIDER=gemini
AI_FALLBACK_PROVIDER=rules
GEMINI_TEXT_MODEL=gemini-3.6-flash
GEMINI_VISION_MODEL=gemini-3.6-flash
```

Run the backend on `http://127.0.0.1:8001`:

```powershell
Set-Location "G:\TrustBuild\trustguard-ai"
& ".\.venv\Scripts\python.exe" -m uvicorn app.main:app --app-dir ".\backend" --host 127.0.0.1 --port 8001
```

Run the frontend on `http://localhost:5173`:

```powershell
Set-Location frontend
npm.cmd run dev
```

Never commit `.env` or place API keys in frontend source or `VITE_*` variables. The deterministic rules fallback works without a Gemini key.

## 🔐 Security & Privacy

- API keys are supplied through backend environment variables and excluded from Git.
- Contact details and other supported PII patterns are masked before model analysis.
- Processing is explicit and user-initiated; raw conversation text is not retained by default.
- Model findings must pass schema and evidence validation before appearing in results.
- The backend controls deterministic rules, score calculation, risk bands, and score modifiers.
- AI provides contextual signals, but never directly determines the final risk score.

## 🎯 Use Cases

- Online scam and social-engineering detection
- Suspicious requests involving money, credentials, or identity documents
- Manipulation, isolation, secrecy, urgency, and trust-building patterns
- Early review of potential financial or credential-related scams

TrustGuard AI supports safer decisions; it does not guarantee that a conversation is safe or fraudulent.

## 👨‍💻 Project

**TrustGuard AI**  
AI / Cybersecurity / Full-Stack Development

Built with React, TypeScript, Vite, Python, FastAPI, Google Gemini, deterministic risk analysis, and privacy-focused input processing.
