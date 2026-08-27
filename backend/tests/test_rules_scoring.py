from app.schemas.analysis import ModelSignal
from app.services.preprocessing import parse_messages
from app.services.rule_engine import detect_rule_signals
from app.services.scoring import calculate_score, risk_band


def test_normal_conversation_false_positive_control():
    signals = detect_rule_signals(parse_messages("A: Want coffee Saturday?\nB: Sure, 3pm works.\nA: Great, see you then.\nB: See you!"))
    assert signals == []


def test_investment_word_alone_is_not_grooming():
    signals = detect_rule_signals(parse_messages("A: My diversified investment fund fell today.\nB: Markets fluctuate; speak with your licensed adviser."))
    assert "investment_grooming" not in {s.type for s in signals}


def test_multi_message_detection_and_score():
    messages = parse_messages("A: You are my soulmate, I love you\nB: Can we video call?\nA: Can't video call, camera broken\nA: Do you have savings or crypto?\nA: I trade crypto with guaranteed profit\nA: Use my investment app today only")
    signals = detect_rule_signals(messages)
    types = {s.type for s in signals}
    assert {"rapid_intimacy", "identity_verification_avoidance", "financial_boundary_testing", "investment_grooming", "scarcity_urgency"}.issubset(types)
    result = calculate_score(signals, {s.type: {"rules"} for s in signals}, len(messages))
    assert result.score >= 25
    assert result.band in {"Medium", "High", "Critical"}


def test_risk_band_boundaries():
    assert [risk_band(x) for x in (0, 24, 25, 49, 50, 74, 75, 100)] == ["Low", "Low", "Medium", "Medium", "High", "High", "Critical", "Critical"]


def test_one_signal_cannot_be_critical():
    signal = ModelSignal(type="investment_grooming", severity=5, confidence=1, evidence_message_ids=["m1", "m2"], reason="Repeated grooming")
    assert calculate_score([signal], {signal.type: {"rules", "qwen"}}, 10).score < 75
