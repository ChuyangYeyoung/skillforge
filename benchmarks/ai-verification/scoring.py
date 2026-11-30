"""Exact scoring of the retired Chinese pilot items; no model-based grader."""
import math

DECISIONS = ("通过", "不通过", "信息不足")


def matches(observed, expected):
    if expected is None:
        return observed is None
    return (type(observed) in (int, float) and math.isfinite(observed)
            and abs(observed - expected) <= 0.051)


def score(case, criterion, source, answer):
    values = answer["values"]
    numeric = len(values) == len(case["expected"]) and all(
        matches(v, gold) for v, gold in zip(values, case["expected"])
    )
    if answer["decision"] not in DECISIONS:
        raise ValueError("invalid decision")
    probability = answer["confidence"]
    if type(probability) is not int or not 0 <= probability <= 100:
        raise ValueError("expected confidence from 0 to 100")
    decision = answer["decision"] == case["decision"]
    return {"criterion": criterion == case["criteria"][0],
            "source": source == case["sources"][0], "numeric": numeric,
            "decision": decision, "verified": numeric and decision,
            "confidence": probability / 100, "brier": (probability / 100 - decision) ** 2}
