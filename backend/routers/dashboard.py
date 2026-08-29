import json
import os

from fastapi import APIRouter
from models import DashboardSummary, ModelStatus, CaseSummary
from seed_data import DEMO_CASES, DEMO_COST_ASSUMPTIONS

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])

METRICS_PATH = os.path.join("ml", "artifacts", "evaluation_metrics.json")


def get_model_status() -> ModelStatus:
    if not os.path.exists(METRICS_PATH):
        return ModelStatus(
            trained=False,
            message="Risk model not yet trained. Run the training pipeline to see held-out precision and recall.",
        )
    with open(METRICS_PATH) as f:
        metrics = json.load(f)
    return ModelStatus(
        trained=True,
        message=(
            f"Held-out precision {metrics['precision']:.1%}, "
            f"recall {metrics['recall']:.1%} "
            f"(evaluated on {metrics['test_rows']:,} unseen transactions)."
        ),
    )


@router.get("/summary", response_model=DashboardSummary)
def get_dashboard_summary():
    high_risk_cases = [c for c in DEMO_CASES if c["risk_level"] == "high"]
    needs_review_cases = [c for c in DEMO_CASES if c["status"] == "needs_review"]

    exposure_at_risk = sum(c["amount"] for c in high_risk_cases)
    estimated_review_cost = len(needs_review_cases) * (
        DEMO_COST_ASSUMPTIONS["manual_review_cost_usd"]
        + DEMO_COST_ASSUMPTIONS["customer_friction_cost_usd"]
    )

    return DashboardSummary(
        data_source="demo_seed",
        open_cases_count=len(DEMO_CASES),
        high_risk_count=len(high_risk_cases),
        cases_needing_review=len(needs_review_cases),
        exposure_at_risk_usd=round(exposure_at_risk, 2),
        estimated_review_cost_usd=round(estimated_review_cost, 2),
        model_status=get_model_status(),
        recent_cases=[CaseSummary(**c) for c in DEMO_CASES],
    )