from fastapi import APIRouter, HTTPException
from models import DecisionMatrixResponse, InterventionEstimate, DecisionMemoryResponse
from seed_data import DEMO_CASES
from costs import simulate_all_interventions, realized_harm
from store import get_case_state

router = APIRouter(prefix="/api/decisions", tags=["decisions"])


@router.get("/{case_id}/matrix", response_model=DecisionMatrixResponse)
def get_decision_matrix(case_id: str):
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    results = simulate_all_interventions(case["risk_score"], case["amount"])
    recommended = results[0]["intervention"]

    rationale = (
        f"'{recommended.capitalize()}' has the lowest expected total harm "
        f"(${results[0]['total_expected_harm_usd']:.2f}) among all interventions, "
        f"balancing expected fraud loss, customer friction, and operational cost "
        f"given this case's risk score of {case['risk_score']:.2f}."
    )

    return DecisionMatrixResponse(
        case_id=case_id,
        risk_score=case["risk_score"],
        amount=case["amount"],
        interventions=[InterventionEstimate(**r) for r in results],
        recommended_intervention=recommended,
        rationale=rationale,
    )

@router.get("/{case_id}/memory", response_model=DecisionMemoryResponse)
def get_decision_memory(case_id: str):
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    state = get_case_state(case_id)
    if state is None or state["predicted_interventions"] is None:
        raise HTTPException(
            status_code=400,
            detail="No decision has been made yet for this case, so there is no prediction snapshot to recall.",
        )

    predicted = state["predicted_interventions"]
    recommended = predicted[0]["intervention"]
    chosen = state["analyst_action"]
    predicted_for_chosen = next(p for p in predicted if p["intervention"] == chosen)

    realized_for_chosen_usd = None
    calibration_error = None
    note = (
        "Outcome not yet known — this shows only the prediction made at decision time. "
        "Calibration can only be checked once an outcome is recorded."
    )

    if state["outcome"] is not None:
        realized = realized_harm(chosen, state["outcome"], case["amount"])
        realized_for_chosen_usd = realized["total_expected_harm_usd"]
        calibration_error = round(
            predicted_for_chosen["total_expected_harm_usd"] - realized_for_chosen_usd, 2
        )
        note = (
            f"The simulator predicted ${predicted_for_chosen['total_expected_harm_usd']:.2f} expected harm "
            f"for '{chosen}' before the outcome was known. Given the confirmed outcome, the realized harm "
            f"was ${realized_for_chosen_usd:.2f} — a calibration error of ${calibration_error:.2f}. "
            "Note: this compares the CHOSEN action's predicted vs. realized harm. We cannot observe what "
            "would have happened under the unchosen interventions — that remains a genuine limitation of "
            "counterfactual estimation, not something this system claims to solve."
        )

    return DecisionMemoryResponse(
        case_id=case_id,
        predicted_interventions=[InterventionEstimate(**p) for p in predicted],
        recommended_intervention=recommended,
        chosen_intervention=chosen,
        predicted_harm_for_chosen_usd=predicted_for_chosen["total_expected_harm_usd"],
        outcome=state["outcome"],
        realized_harm_for_chosen_usd=realized_for_chosen_usd,
        calibration_error_usd=calibration_error,
        calibration_note=note,
    )