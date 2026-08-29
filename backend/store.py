"""
In-memory store for analyst decisions, audit trail entries, and outcomes.

IMPORTANT: This is intentionally in-memory for local development. It resets
whenever the backend restarts. This is a deliberate simplification for the
current build stage — migrating to PostgreSQL is a planned later step, not
an oversight.
"""

from datetime import datetime, timedelta
from seed_data import DEMO_CASES

CASE_STATE: dict[str, dict] = {}


def _seed_audit_trail(case: dict) -> list[dict]:
    created = datetime.fromisoformat(case["created_at"])
    steps = [
        "Transaction received",
        "Features extracted",
        "Risk evaluated",
        "Evidence generated",
        "Counterfactual interventions simulated",
        "Recommendation produced",
    ]
    return [
        {"step": s, "detail": None, "timestamp": (created + timedelta(seconds=i)).isoformat()}
        for i, s in enumerate(steps)
    ]


def _init_case_state(case_id: str) -> dict | None:
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        return None
    state = {
        "audit_trail": _seed_audit_trail(case),
        "analyst_action": None,
        "is_override": None,
        "override_reason": None,
        "decided_at": None,
        "predicted_interventions": None,  # snapshot taken at decision time
        "outcome": None,
        "outcome_recorded_at": None,
        "regret": None,
    }
    CASE_STATE[case_id] = state
    return state


def get_case_state(case_id: str) -> dict | None:
    if case_id not in CASE_STATE:
        return _init_case_state(case_id)
    return CASE_STATE[case_id]


def append_audit(case_id: str, step: str, detail: str | None = None):
    state = get_case_state(case_id)
    if state is None:
        return
    state["audit_trail"].append(
        {"step": step, "detail": detail, "timestamp": datetime.utcnow().isoformat()}
    )