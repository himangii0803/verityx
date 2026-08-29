"""
Assembles real, structured, backend-owned data about a case into a single
context blob for the AI Investigation Copilot. The Copilot is instructed
to answer ONLY from this context — it must not invent case facts, and it
must say when something isn't available rather than guess.
"""

import json

from seed_data import DEMO_CASES, DEMO_CASE_DETAILS, DEMO_ENTITY_GRAPHS
from costs import simulate_all_interventions
from store import get_case_state


def build_case_context(case_id: str) -> str:
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        return json.dumps({"error": f"No case found with id {case_id}"})

    detail = DEMO_CASE_DETAILS.get(case_id, {})
    decision_matrix = simulate_all_interventions(case["risk_score"], case["amount"])
    graph = DEMO_ENTITY_GRAPHS.get(case_id)
    state = get_case_state(case_id) or {}

    context = {
        "case": case,
        "signals": detail.get("signals", []),
        "evidence_for_intervention": detail.get("evidence_for_intervention", []),
        "evidence_against_intervention": detail.get("evidence_against_intervention", []),
        "evidence_missing": detail.get("evidence_missing", []),
        "decision_matrix": decision_matrix,
        "recommended_intervention": decision_matrix[0]["intervention"],
        "entity_relationships": graph,
        "analyst_action": state.get("analyst_action"),
        "is_override": state.get("is_override"),
        "override_reason": state.get("override_reason"),
        "outcome": state.get("outcome"),
        "regret": state.get("regret"),
    }
    return json.dumps(context, indent=2, default=str)