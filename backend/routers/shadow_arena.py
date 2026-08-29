import json
import os
from fastapi import APIRouter, HTTPException

from models import ShadowArenaResponse, PolicyMetrics, CaseComparison
from seed_data import DEMO_CASES
from costs import simulate_all_interventions

router = APIRouter(prefix="/api/shadow-arena", tags=["shadow-arena"])

CHAMPION_METRICS_PATH = os.path.join("ml", "artifacts", "evaluation_metrics.json")
CHALLENGER_METRICS_PATH = os.path.join("ml", "artifacts", "challenger_metrics.json")


def _load_metrics(path: str) -> dict:
    if not os.path.exists(path):
        raise HTTPException(
            status_code=404,
            detail=f"Metrics not found at {path}. Run the corresponding evaluation script first.",
        )
    with open(path) as f:
        return json.load(f)


@router.get("/compare", response_model=ShadowArenaResponse)
def compare_policies():
    champion_raw = _load_metrics(CHAMPION_METRICS_PATH)
    challenger_raw = _load_metrics(CHALLENGER_METRICS_PATH)

    comparisons = []
    champion_total = 0.0
    challenger_total = 0.0
    differing = 0

    for case in DEMO_CASES:
        champ_results = simulate_all_interventions(case["risk_score"], case["amount"], policy="champion")
        chall_results = simulate_all_interventions(case["risk_score"], case["amount"], policy="challenger")

        champ_top = champ_results[0]
        chall_top = chall_results[0]
        differs = champ_top["intervention"] != chall_top["intervention"]
        if differs:
            differing += 1

        champion_total += champ_top["total_expected_harm_usd"]
        challenger_total += chall_top["total_expected_harm_usd"]

        comparisons.append(CaseComparison(
            case_id=case["id"],
            champion_recommendation=champ_top["intervention"],
            champion_harm_usd=champ_top["total_expected_harm_usd"],
            challenger_recommendation=chall_top["intervention"],
            challenger_harm_usd=chall_top["total_expected_harm_usd"],
            recommendations_differ=differs,
        ))

    return ShadowArenaResponse(
        champion_metrics=PolicyMetrics(
            precision=champion_raw["precision"],
            recall=champion_raw["recall"],
            f1_score=champion_raw["f1_score"],
            decision_threshold=champion_raw["decision_threshold"],
            confusion_matrix=champion_raw["confusion_matrix"],
        ),
        challenger_metrics=PolicyMetrics(
            precision=challenger_raw["precision"],
            recall=challenger_raw["recall"],
            f1_score=challenger_raw["f1_score"],
            decision_threshold=challenger_raw["decision_threshold"],
            confusion_matrix=challenger_raw["confusion_matrix"],
        ),
        case_comparisons=comparisons,
        cases_with_differing_recommendations=differing,
        champion_total_harm_usd=round(champion_total, 2),
        challenger_total_harm_usd=round(challenger_total, 2),
    )