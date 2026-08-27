from uuid import uuid4

from app.config import Settings
from app.schemas.analysis import AnalysisMetadata, AnalysisResponse, Message, ModelSignal, SignalResult, TimelineEvent
from app.services.guidance import recommended_actions
from app.services.provider_router import analyze_with_selected_provider, provider_name, selected_text_model
from app.services.rule_engine import detect_rule_signals
from app.services.scoring import calculate_score
from app.taxonomy import PROMPT_VERSION, TAXONOMY

STAGES = {
    "rapid_intimacy": ("rapport", "Rapid intimacy"), "manufactured_similarity": ("rapport", "Manufactured similarity"),
    "emotional_dependency": ("dependency", "Emotional dependency"), "isolation": ("isolation", "Isolation or secrecy"),
    "platform_migration": ("isolation", "Platform migration"), "identity_verification_avoidance": ("verification", "Verification avoidance"),
    "authority_status_construction": ("rapport", "Authority construction"), "financial_boundary_testing": ("financial", "Financial probing"),
    "investment_grooming": ("investment", "Investment grooming"), "scarcity_urgency": ("pressure", "Urgency or pressure"),
    "recovery_escalation_behaviour": ("recovery", "Recovery manipulation"), "inconsistency_narrative_drift": ("verification", "Narrative inconsistency"),
}


def _merge(rule_signals: list[ModelSignal], model_signals: list[ModelSignal], model_source: str) -> tuple[list[ModelSignal], dict[str, set[str]]]:
    grouped: dict[str, list[tuple[ModelSignal, str]]] = {}
    for signal in rule_signals:
        grouped.setdefault(signal.type, []).append((signal, "rules"))
    for signal in model_signals:
        grouped.setdefault(signal.type, []).append((signal, model_source))
    merged, sources = [], {}
    for signal_type, entries in grouped.items():
        sources[signal_type] = {source for _, source in entries}
        ids = list(dict.fromkeys(identifier for signal, _ in entries for identifier in signal.evidence_message_ids))
        best = max((signal for signal, _ in entries), key=lambda item: item.confidence)
        merged.append(best.model_copy(update={"severity": max(s.severity for s, _ in entries), "confidence": min(.98, max(s.confidence for s, _ in entries) + (.04 if len(entries) > 1 else 0)), "evidence_message_ids": ids[:8]}))
    return merged, sources


async def analyze(messages: list[Message], settings: Settings, save_result: bool) -> AnalysisResponse:
    rule_signals = detect_rule_signals(messages)
    model_result = await analyze_with_selected_provider(messages, settings)
    model_signals = model_result.signals if model_result else []
    contributed = bool(model_signals)
    model_source = provider_name(settings)
    merged, sources = _merge(rule_signals, model_signals, model_source)
    merged.sort(key=lambda signal: int(signal.evidence_message_ids[0][1:]))
    uncertainties = list(model_result.uncertainties) if contributed else [f"{model_source.title()} is not configured, unavailable, or produced no validated findings; contextual model analysis was not included."]
    uncertainties.append("Conversation context and independent identity verification are not available to this assessment.")
    score = calculate_score(merged, sources, len(messages), len(uncertainties))
    evidence_ids = {identifier for signal in merged for identifier in signal.evidence_message_ids}
    signal_results = [SignalResult(**signal.model_dump(), title=TAXONOMY[signal.type].title, description=TAXONOMY[signal.type].description, why_it_matters=TAXONOMY[signal.type].why_it_matters, sources=sorted(sources[signal.type])) for signal in merged]
    timeline = [TimelineEvent(stage=STAGES[s.type][0], title=STAGES[s.type][1], message_id=s.evidence_message_ids[0], summary=s.reason) for s in merged]
    ranked = sorted(merged, key=lambda item: TAXONOMY[item.type].weight * item.severity * item.confidence, reverse=True)
    return AnalysisResponse(
        analysis_id=str(uuid4()), risk_score=score.score, risk_band=score.band, overall_confidence=score.confidence,
        top_concerns=[TAXONOMY[item.type].title for item in ranked[:3]], signals=signal_results,
        evidence_messages=[message for message in messages if message.id in evidence_ids], timeline=timeline,
        uncertainties=uncertainties, recommended_actions=recommended_actions(score.band, [item.type for item in ranked], len(messages) < 7), scoring_factors=score.factors,
        disclaimer="These findings are risk signals, not proof of fraud. The score is a prototype risk indicator—not a probability, verdict, or identity determination.",
        metadata=AnalysisMetadata(analysis_mode="hybrid" if contributed else "rule-based", model_version=selected_text_model(settings) if contributed else "not-used", prompt_version=PROMPT_VERSION, retention_status="Result retained temporarily in memory" if save_result else "Raw conversation not saved", processed_message_count=len(messages), model_attempted=settings.selected_provider_key_present),
    )
