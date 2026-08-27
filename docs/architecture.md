# Architecture

## Request flow

```mermaid
sequenceDiagram
  actor User
  participant UI as React UI
  participant API as FastAPI
  participant Prep as Parser / PII mask
  participant Rules as Rules
  participant Gemini as Gemini (primary, optional)
  participant Score as Validator / scorer
  User->>UI: Paste chat + explicit consent
  UI->>API: POST /api/v1/analyze/text
  API->>Prep: Normalize and assign stable IDs
  par Explainable scan
    Prep->>Rules: Redacted messages
  and Contextual scan when configured
    Prep->>Gemini: IDs + speakers + redacted text
  end
  Gemini-->>Score: Strict structured findings
  Rules-->>Score: Grounded findings
  Score->>Score: Remove invalid evidence, merge, calculate
  Score-->>UI: Safety report
```

## Boundaries and decisions

- `preprocessing.py` owns normalization, speaker parsing, IDs, and masking.
- `taxonomy.py` is the single source for the 12 signals, weights, explanations, patterns, and actions.
- `rule_engine.py` requires pattern support and specifically prevents a lone investing keyword from driving risk.
- `gemini_client.py` is the primary optional adapter; `provider_router.py` owns selection and preserves `qwen_client.py` for future use. Conversation instructions are inert data.
- `scoring.py` owns the final score. The model never supplies it.
- `analysis.py` validates/merges sources and derives timeline events only from real evidence.
- `guidance.py` supplies bounded non-confrontational actions.
- The frontend holds only current view state. The API stores no raw chat or result by default.

## Failure behavior

No key, timeout, HTTP failure, malformed JSON after one repair, or unsupported evidence causes a transparent rule-based result. Safe API errors do not return stack traces. A backend outage becomes an actionable input-screen error.
