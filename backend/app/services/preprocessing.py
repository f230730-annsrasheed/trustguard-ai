import re

from app.schemas.analysis import Message

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)")
ACCOUNT_RE = re.compile(r"\b\d{9,18}\b")
SENSITIVE_URL_RE = re.compile(r"https?://[^\s]+", re.I)
LINE_RE = re.compile(r"^(?:\[(?P<time>[^\]]{1,30})\]\s*)?(?P<speaker>[^:\-\n]{1,40}?)\s*(?::|\s-\s)\s*(?P<text>.+)$")


def mask_pii(text: str) -> str:
    text = EMAIL_RE.sub("[EMAIL REDACTED]", text)
    text = PHONE_RE.sub("[PHONE REDACTED]", text)
    text = ACCOUNT_RE.sub("[ACCOUNT REDACTED]", text)

    def redact_url(match: re.Match[str]) -> str:
        url = match.group(0)
        if "?" in url:
            return url.split("?", 1)[0] + "?[QUERY REDACTED]"
        return url

    return SENSITIVE_URL_RE.sub(redact_url, text)


def normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return "\n".join(re.sub(r"[ \t]+", " ", line).strip() for line in text.split("\n") if line.strip())


def parse_messages(text: str) -> list[Message]:
    normalized = normalize_text(text)
    messages: list[Message] = []
    for line in normalized.splitlines():
        match = LINE_RE.match(line)
        if match:
            speaker = match.group("speaker").strip()
            timestamp = match.group("time")
            content = match.group("text").strip()
        else:
            speaker, timestamp, content = "Unknown", None, line
        if messages and speaker == "Unknown" and messages[-1].speaker == "Unknown":
            previous = messages[-1]
            combined = f"{previous.text}\n{content}"
            messages[-1] = previous.model_copy(update={"text": combined, "redacted_text": mask_pii(combined)})
            continue
        messages.append(Message(id=f"m{len(messages) + 1}", speaker=speaker, timestamp=timestamp, text=content, redacted_text=mask_pii(content)))
    return messages


def model_conversation(messages: list[Message]) -> str:
    return "\n".join(f"{message.id} | {message.speaker}: {message.redacted_text}" for message in messages)
