from dataclasses import dataclass

from app.schemas.analysis import ModelSignal
from app.taxonomy import RISK_THRESHOLDS, TAXONOMY


@dataclass
class ScoreResult:
    score: int
    band: str
    confidence: float
    factors: list[str]


def risk_band(score: int) -> str:
    return next(label for minimum, label in RISK_THRESHOLDS if score >= minimum)


def calculate_score(signals: list[ModelSignal], sources: dict[str, set[str]], message_count: int, uncertainty_count: int = 0) -> ScoreResult:
    base = 0.0
    confidence_parts: list[float] = []
    contribution_details: list[str] = []
    for signal in signals:
        contribution = TAXONOMY[signal.type].weight * (signal.severity / 5) * signal.confidence
        # Repetition and corroboration are intentionally small and explicitly capped.
        repetition = min(1.15, 1 + 0.04 * max(0, len(signal.evidence_message_ids) - 1))
        corroboration = 1.08 if len(sources.get(signal.type, set())) > 1 else 1.0
        adjusted = contribution * repetition * corroboration
        base += adjusted
        confidence_parts.append(signal.confidence)
        contribution_details.append(f"{TAXONOMY[signal.type].title}: {adjusted:.1f} weighted points before global modifiers")

    ordered_types = [signal.type for signal in signals]
    trust = {"rapid_intimacy", "manufactured_similarity", "emotional_dependency", "isolation"}
    escalation = {"financial_boundary_testing", "investment_grooming", "scarcity_urgency", "recovery_escalation_behaviour"}
    chronology_bonus = 1.12 if trust.intersection(ordered_types) and escalation.intersection(ordered_types) else 1.0
    # Several distinct supported patterns are stronger than one repeated pattern.
    # This is applied after type-level merging and is capped at 18%.
    multi_pattern_modifier = min(1.18, 1 + max(0, len(signals) - 2) * 0.03)
    short_penalty = 0.72 if message_count < 4 else (0.88 if message_count < 7 else 1.0)
    uncertainty_penalty = max(0.82, 1 - uncertainty_count * 0.025)
    # Calibration factor maps the taxonomy's conservative weighted contributions
    # onto the 0-100 prototype bands; thresholds remain decision aids, not probabilities.
    calibration_factor = 2.2
    unclamped = base * chronology_bonus * multi_pattern_modifier * short_penalty * uncertainty_penalty * calibration_factor
    score = round(min(100, max(0, unclamped)))
    # Critical requires a genuine multi-pattern case.
    if len(signals) < 4:
        score = min(score, 74)
    overall = sum(confidence_parts) / len(confidence_parts) if confidence_parts else 0.72
    overall *= min(1.0, message_count / 8) if message_count < 8 else 1.0
    overall *= uncertainty_penalty
    factors = contribution_details[:5] + [
        f"Base weighted total: {base:.1f}",
        f"Chronology modifier: {chronology_bonus:.2f} (cap 1.12)",
        f"Distinct-pattern modifier: {multi_pattern_modifier:.2f} (cap 1.18)",
        f"Conversation-length modifier: {short_penalty:.2f}",
        f"Uncertainty modifier: {uncertainty_penalty:.2f} (floor 0.82)",
        f"Prototype scale factor: {calibration_factor:.2f}; final value clamped to 0–100",
    ]
    return ScoreResult(score, risk_band(score), round(max(0.05, min(0.99, overall)), 2), factors)
