from fastapi import APIRouter, HTTPException
from models import OutcomeRequest, RegretResult, AutopsyResponse, AuditEntry, Signal
from seed_data import DEMO_CASES, DEMO_CASE_DETAILS
from costs import simulate_all_interventions, realized_harm, INTERVENTIONS
from store import get_case_state, append_audit

router = APIRouter(prefix="/api/outcomes", tags=["outcomes"])


def _get_case(case_id: str) -> dict:
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")
    return case


def _compute_regret(case: dict, actual_action: str, outcome: str) -> RegretResult:
    amount = case["amount"]
    actual = realized_harm(actual_action, outcome, amount)
    all_realized = [realized_harm(i, outcome, amount) for i in INTERVENTIONS]
    best = min(all_realized, key=lambda r: r["total_expected_harm_usd"])
    regret = actual["total_expected_harm_usd"] - best["total_expected_harm_usd"]

    explanation = (
        f"Given the confirmed outcome ('{outcome}'), the best possible action in hindsight "
        f"was '{best['intervention']}' (${best['total_expected_harm_usd']:.2f} harm). "
        f"The action actually taken, '{actual_action}', resulted in ${actual['total_expected_harm_usd']:.2f} harm — "
        f"a decision regret of ${regret:.2f}."
    )

    return RegretResult(
        actual_action=actual_action,
        actual_harm_usd=actual["total_expected_harm_usd"],
        best_hindsight_action=best["intervention"],
        best_hindsight_harm_usd=best["total_expected_harm_usd"],
        regret_usd=round(regret, 2),
        explanation=explanation,
    )


def _build_autopsy(case_id: str) -> AutopsyResponse:
    case = _get_case(case_id)
    state = get_case_state(case_id)
    if state["outcome"] is None:
        raise HTTPException(status_code=400, detail="No outcome recorded yet for this case.")

    detail = DEMO_CASE_DETAILS.get(case_id, {})
    results = simulate_all_interventions(case["risk_score"], case["amount"])
    recommended = results[0]["intervention"]

    return AutopsyResponse(
        case_id=case_id,
        merchant=case["merchant"],
        amount=case["amount"],
        risk_score=case["risk_score"],
        signals=[Signal(**s) for s in detail.get("signals", [])],
        evidence_for_intervention=detail.get("evidence_for_intervention", []),
        evidence_against_intervention=detail.get("evidence_against_intervention", []),
        evidence_missing=detail.get("evidence_missing", []),
        recommended_intervention=recommended,
        actual_action=state["analyst_action"],
        is_override=state["is_override"],
        override_reason=state["override_reason"],
        outcome=state["outcome"],
        regret=RegretResult(**state["regret"]),
        audit_trail=[AuditEntry(**e) for e in state["audit_trail"]],
    )


@router.post("/{case_id}", response_model=AutopsyResponse)
def record_outcome(case_id: str, body: OutcomeRequest):
    case = _get_case(case_id)
    if body.outcome not in ("fraud", "legitimate"):
        raise HTTPException(status_code=400, detail="outcome must be 'fraud' or 'legitimate'")

    state = get_case_state(case_id)
    if state["analyst_action"] is None:
        raise HTTPException(
            status_code=400,
            detail="Cannot record an outcome before a decision has been made. Take an action first.",
        )

    from datetime import datetime
    state["outcome"] = body.outcome
    state["outcome_recorded_at"] = datetime.utcnow().isoformat()
    append_audit(case_id, "Outcome received", f"Outcome confirmed as '{body.outcome}'")

    regret = _compute_regret(case, state["analyst_action"], body.outcome)
    state["regret"] = regret.dict()
    append_audit(case_id, "Decision regret calculated", regret.explanation)
    append_audit(case_id, "Autopsy generated", None)

    return _build_autopsy(case_id)


@router.get("/{case_id}/autopsy", response_model=AutopsyResponse)
def get_autopsy(case_id: str):
    return _build_autopsy(case_id)