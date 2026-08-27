import re
from collections import defaultdict

from app.schemas.analysis import Message, ModelSignal
from app.taxonomy import TAXONOMY


def detect_rule_signals(messages: list[Message]) -> list[ModelSignal]:
    matches: dict[str, list[str]] = defaultdict(list)
    pattern_hits: dict[str, set[int]] = defaultdict(set)
    for index, message in enumerate(messages):
        lowered = message.redacted_text.lower()
        for signal_type, definition in TAXONOMY.items():
            for pattern_index, pattern in enumerate(definition.patterns):
                if re.search(pattern, lowered, re.I):
                    matches[signal_type].append(message.id)
                    pattern_hits[signal_type].add(pattern_index)

    findings: list[ModelSignal] = []
    for signal_type, evidence in matches.items():
        unique_ids = list(dict.fromkeys(evidence))
        distinct_patterns = len(pattern_hits[signal_type])
        # Investment language alone is common; require corroborating phrases or repetition.
        if signal_type == "investment_grooming" and distinct_patterns < 2:
            continue
        severity = min(5, 1 + len(unique_ids) + (1 if distinct_patterns > 1 else 0))
        confidence = min(0.94, 0.58 + 0.09 * len(unique_ids) + 0.06 * max(0, distinct_patterns - 1))
        definition = TAXONOMY[signal_type]
        findings.append(ModelSignal(
            type=signal_type,
            severity=severity,
            confidence=round(confidence, 2),
            evidence_message_ids=unique_ids[:6],
            reason=f"Detected {definition.title.lower()} language across {len(unique_ids)} message(s).",
            alternative_explanation="The wording may be benign when viewed in fuller relationship or cultural context.",
        ))
    return findings
