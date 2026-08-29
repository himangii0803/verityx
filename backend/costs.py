"""
False-positive / harm cost framework for Verityx's counterfactual decision engine.

Supports named "policies" — Champion (the currently active strategy) and
Challenger (an experimental alternative) — so Shadow Arena can compare them
side by side without either affecting real decisions.
"""

from typing import Literal

Intervention = Literal["approve", "verify", "hold", "review", "block"]

INTERVENTIONS: list[Intervention] = ["approve", "verify", "hold", "review", "block"]

# --- Champion policy: the currently active, production strategy ---
CHAMPION_LOSS_MITIGATION: dict[Intervention, float] = {
    "approve": 0.0, "verify": 0.5, "hold": 0.85, "review": 0.7, "block": 1.0,
}
CHAMPION_FRICTION_COST: dict[Intervention, float] = {
    "approve": 0.0, "verify": 1.50, "hold": 6.00, "review": 3.00, "block": 9.00,
}
CHAMPION_OPERATIONAL_COST: dict[Intervention, float] = {
    "approve": 0.0, "verify": 0.50, "hold": 1.00, "review": 4.50, "block": 1.00,
}
CHAMPION_THRESHOLD = 0.5

# --- Challenger policy: an experimental, more loss-averse strategy that
# tolerates more customer friction in exchange for catching more fraud.
# Lower classification threshold (flags more cases as risky) and cheaper
# perceived friction cost for stronger interventions. ---
CHALLENGER_LOSS_MITIGATION: dict[Intervention, float] = {
    "approve": 0.0, "verify": 0.55, "hold": 0.9, "review": 0.75, "block": 1.0,
}
CHALLENGER_FRICTION_COST: dict[Intervention, float] = {
    "approve": 0.0, "verify": 1.20, "hold": 4.00, "review": 2.50, "block": 6.00,
}
CHALLENGER_OPERATIONAL_COST: dict[Intervention, float] = {
    "approve": 0.0, "verify": 0.50, "hold": 1.00, "review": 4.50, "block": 1.00,
}
CHALLENGER_THRESHOLD = 0.35

POLICIES = {
    "champion": {
        "loss_mitigation": CHAMPION_LOSS_MITIGATION,
        "friction_cost": CHAMPION_FRICTION_COST,
        "operational_cost": CHAMPION_OPERATIONAL_COST,
    },
    "challenger": {
        "loss_mitigation": CHALLENGER_LOSS_MITIGATION,
        "friction_cost": CHALLENGER_FRICTION_COST,
        "operational_cost": CHALLENGER_OPERATIONAL_COST,
    },
}


def expected_harm(intervention: Intervention, risk_score: float, amount: float, policy: str = "champion") -> dict:
    p = POLICIES[policy]
    p_fraud = risk_score
    p_legit = 1 - risk_score

    expected_loss = p_fraud * amount * (1 - p["loss_mitigation"][intervention])
    expected_friction_cost = p_legit * p["friction_cost"][intervention]
    operational_cost = p["operational_cost"][intervention]

    total = expected_loss + expected_friction_cost + operational_cost

    return {
        "intervention": intervention,
        "expected_loss_usd": round(expected_loss, 2),
        "expected_friction_cost_usd": round(expected_friction_cost, 2),
        "operational_cost_usd": round(operational_cost, 2),
        "total_expected_harm_usd": round(total, 2),
    }


def simulate_all_interventions(risk_score: float, amount: float, policy: str = "champion") -> list[dict]:
    results = [expected_harm(i, risk_score, amount, policy) for i in INTERVENTIONS]
    results.sort(key=lambda r: r["total_expected_harm_usd"])
    for rank, r in enumerate(results, start=1):
        r["rank"] = rank
    return results


def realized_harm(intervention: Intervention, outcome: str, amount: float, policy: str = "champion") -> dict:
    risk_score = 1.0 if outcome == "fraud" else 0.0
    return expected_harm(intervention, risk_score, amount, policy)