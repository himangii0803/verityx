from datetime import datetime
from fastapi import APIRouter, HTTPException
from models import ReviewState, DecisionActionRequest, AuditEntry
from seed_data import DEMO_CASES
from costs import simulate_all_interventions, INTERVENTIONS
from store import get_case_state, append_audit

router = APIRouter(prefix="/api/review", tags=["review"])


def _get_case(case_id: str) -> dict:
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
    return case


@router.get("/{case_id}", response_model=ReviewState)
def get_review_state(case_id: str):
    case = _get_case(case_id)
    state = get_case_state(case_id)
    results = simulate_all_interventions(case["risk_score"], case["amount"])
    recommended = results[0]["intervention"]

    return ReviewState(
        case_id=case_id,
        recommended_intervention=recommended,
        analyst_action=state["analyst_action"],
        is_override=state["is_override"],
        override_reason=state["override_reason"],
        decided_at=state["decided_at"],
        outcome=state["outcome"],
        outcome_recorded_at=state["outcome_recorded_at"],
        audit_trail=[AuditEntry(**e) for e in state["audit_trail"]],
    )


@router.post("/{case_id}/act", response_model=ReviewState)
def take_action(case_id: str, body: DecisionActionRequest):
    case = _get_case(case_id)
    if body.action not in INTERVENTIONS:
        raise HTTPException(status_code=400, detail=f"Invalid action '{body.action}'")

    results = simulate_all_interventions(case["risk_score"], case["amount"])
    recommended = results[0]["intervention"]
    is_override = body.action != recommended

    if is_override and not body.override_reason:
        raise HTTPException(
            status_code=400,
            detail="An override reason is required when the analyst action differs from the recommendation.",
        )

    state = get_case_state(case_id)
    state["analyst_action"] = body.action
    state["is_override"] = is_override
    state["override_reason"] = body.override_reason
    state["decided_at"] = datetime.utcnow().isoformat()
    state["predicted_interventions"] = results  # snapshot for Counterfactual Decision Memory

    detail = (
        f"Analyst chose '{body.action}'"
        + (f" (override of recommended '{recommended}'; reason: {body.override_reason})" if is_override else " (matches recommendation)")
    )
    append_audit(case_id, "Human decision taken", detail)

    return get_review_state(case_id)