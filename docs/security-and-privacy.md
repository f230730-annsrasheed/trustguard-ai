# Security and privacy

## Data lifecycle

1. The user deliberately pastes content and checks consent.
2. The API rejects missing consent, short input, and oversized requests.
3. Messages are normalized and unnecessary PII is masked in memory.
4. Gemini receives only masked text when configured; Qwen remains an optional future adapter.
5. The response includes redacted evidence. No raw-chat database or file is created.

## Controls implemented

- Backend-only environment secrets; `.env` and `.env.local` are ignored.
- Email, phone, 9–18 digit account-like number, and sensitive URL-query redaction.
- Fixed model taxonomy, prompt-injection instruction, strict Pydantic validation, real-ID allow-list.
- CORS allow-list, JSON content limit, conversation cap, per-IP in-process request window.
- Model timeout and one bounded repair retry.
- Structured operational logs without raw content.
- Non-accusatory disclaimer and safe guidance; no confrontation, doxxing, retaliation, entrapment, or test payments.

## Threats and residual risk

Regex masking cannot guarantee removal of every PII format. Rules may produce false positives/negatives, especially with sarcasm, missing context, or new language variants. IP rate limiting is instance-local. For cloud deployment, add API Gateway quotas/WAF, TLS, centralized secret management, dependency scanning, privacy review, retention monitoring, and explicit regional data-processing disclosure.

Screenshot upload stays unavailable until MIME, extension, magic bytes, dimension validation, count/size limits, randomized temporary names, an account-authorized Gemini multimodal model, extraction confidence, editable user review, and guaranteed cleanup are all enabled.
