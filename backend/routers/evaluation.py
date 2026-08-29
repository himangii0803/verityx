import json
import os
from fastapi import APIRouter, HTTPException

from store import CASE_STATE
from seed_data import DEMO_CASES

router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])

METRICS_PATH = os.path.join("ml", "artifacts", "evaluation_metrics.json")
METADATA_PATH = os.path.join("ml", "artifacts", "model_metadata.json")


@router.get("/metrics")
def get_evaluation_metrics():
    if not os.path.exists(METRICS_PATH):
        raise HTTPException(
            status_code=404,
            detail="No evaluation metrics found. Run 'python -m ml.evaluate' first.",
        )

    with open(METRICS_PATH) as f:
        metrics = json.load(f)

    model_metadata = {}
    if os.path.exists(METADATA_PATH):
        with open(METADATA_PATH) as f:
            model_metadata = json.load(f)

    return {
        "source": "real_holdout_evaluation",
        "metrics": metrics,
        "model_metadata": model_metadata,
    }


@router.get("/regret-summary")
def get_regret_summary():
    """
    Aggregates Decision Regret across every demo case that currently has a
    recorded outcome. This is computed live from in-memory case state, not
    hardcoded — cases without a resolved outcome are simply excluded.
    """
    resolved = []
    for case_id, state in CASE_STATE.items():
        if state.get("regret") is None:
            continue
        case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
        if case is None:
            continue
        resolved.append({
            "case_id": case_id,
            "merchant": case["merchant"],
            "actual_action": state["regret"]["actual_action"],
            "best_hindsight_action": state["regret"]["best_hindsight_action"],
            "regret_usd": state["regret"]["regret_usd"],
            "outcome": state["outcome"],
            "was_override": state["is_override"],
        })

    total_regret = round(sum(r["regret_usd"] for r in resolved), 2)
    avg_regret = round(total_regret / len(resolved), 2) if resolved else 0.0
    zero_regret_count = sum(1 for r in resolved if r["regret_usd"] == 0)

    return {
        "resolved_case_count": len(resolved),
        "total_regret_usd": total_regret,
        "average_regret_usd": avg_regret,
        "zero_regret_decisions": zero_regret_count,
        "cases": resolved,
    }