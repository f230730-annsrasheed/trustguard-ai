import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.config import Settings
from app.services.analysis import analyze
from app.services.preprocessing import parse_messages


async def main() -> int:
    cases = [json.loads(line) for line in (Path(__file__).parent / "labelled_cases.jsonl").read_text(encoding="utf-8").splitlines() if line]
    correct = false_positives = valid_evidence = 0
    tp = fp = fn = 0
    failures = []
    for case in cases:
        messages = parse_messages(case["conversation"])
        result = await analyze(messages, Settings(qwen_api_key=""), False)
        actual = {signal.type for signal in result.signals}
        expected = set(case["expected_signals"])
        band_ok = result.risk_band in case["expected_bands"]
        correct += band_ok
        tp += len(actual & expected); fp += len(actual - expected); fn += len(expected - actual)
        if not expected and actual:
            false_positives += 1
        ids = {message.id for message in messages}
        evidence_ok = all(set(signal.evidence_message_ids).issubset(ids) for signal in result.signals)
        valid_evidence += evidence_ok
        print(f"{case['id']:<25} expected={case['expected_bands']} actual={result.risk_band:<8} score={result.risk_score:>3} signals={sorted(actual)}")
        if not band_ok or not evidence_ok:
            failures.append(case["id"])
    precision = tp / (tp + fp) if tp + fp else 1
    recall = tp / (tp + fn) if tp + fn else 1
    print(f"\nBand accuracy: {correct}/{len(cases)} ({correct/len(cases):.1%})")
    print(f"Signal precision: {precision:.1%}; recall: {recall:.1%}")
    print(f"Safe-case false positives: {false_positives}; evidence validity: {valid_evidence}/{len(cases)}")
    print(f"Failed cases: {failures or 'none'}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
