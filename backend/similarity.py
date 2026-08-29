"""
Finds similar historical cases using a simple, explainable distance metric
over interpretable features: transaction amount (log-scaled, since amounts
span orders of magnitude), risk score, and risk level match. This is
deliberately transparent rather than a black-box embedding search — an
analyst should be able to see WHY two cases were considered similar.
"""

import math

from seed_data import DEMO_CASES


def _distance(case_a: dict, case_b: dict) -> float:
    # Log-scale amount so a $40 vs $50 difference isn't treated the same
    # as a $4000 vs $5000 difference.
    amount_a = math.log(case_a["amount"] + 1)
    amount_b = math.log(case_b["amount"] + 1)
    amount_dist = abs(amount_a - amount_b)

    score_dist = abs(case_a["risk_score"] - case_b["risk_score"])

    level_penalty = 0.0 if case_a["risk_level"] == case_b["risk_level"] else 0.3

    return amount_dist + (score_dist * 3) + level_penalty


def find_similar_cases(case_id: str, top_n: int = 3) -> list[dict]:
    target = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if target is None:
        return []

    candidates = [c for c in DEMO_CASES if c["id"] != case_id]
    scored = []
    for c in candidates:
        dist = _distance(target, c)
        similarity_basis = []
        if abs(target["risk_score"] - c["risk_score"]) < 0.15:
            similarity_basis.append("comparable risk score")
        if target["risk_level"] == c["risk_level"]:
            similarity_basis.append("same risk level")
        amount_ratio = c["amount"] / target["amount"] if target["amount"] else 0
        if 0.5 <= amount_ratio <= 2.0:
            similarity_basis.append("comparable transaction amount")
        if not similarity_basis:
            similarity_basis.append("nearest available match on amount and risk score")

        scored.append({
            "case_id": c["id"],
            "merchant": c["merchant"],
            "amount": c["amount"],
            "risk_level": c["risk_level"],
            "risk_score": c["risk_score"],
            "status": c["status"],
            "similarity_basis": similarity_basis,
            "distance": dist,
        })

    scored.sort(key=lambda s: s["distance"])
    top = scored[:top_n]
    for s in top:
        del s["distance"]  # internal-only, not meaningful to show as a raw number
    return top