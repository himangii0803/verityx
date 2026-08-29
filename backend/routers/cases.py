from fastapi import APIRouter, HTTPException
from models import CaseDetail, Signal, SimilarCasesResponse, SimilarCase
from seed_data import DEMO_CASES, DEMO_CASE_DETAILS
from similarity import find_similar_cases

router = APIRouter(prefix="/api/cases", tags=["cases"])


@router.get("/{case_id}", response_model=CaseDetail)
def get_case_detail(case_id: str):
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    detail = DEMO_CASE_DETAILS.get(case_id, {})

    return CaseDetail(
        **case,
        signals=[Signal(**s) for s in detail.get("signals", [])],
        evidence_for_intervention=detail.get("evidence_for_intervention", []),
        evidence_against_intervention=detail.get("evidence_against_intervention", []),
        evidence_missing=detail.get("evidence_missing", []),
    )


@router.get("/{case_id}/similar", response_model=SimilarCasesResponse)
def get_similar_cases(case_id: str):
    case = next((c for c in DEMO_CASES if c["id"] == case_id), None)
    if case is None:
        raise HTTPException(status_code=404, detail=f"Case {case_id} not found")

    similar = find_similar_cases(case_id, top_n=3)
    return SimilarCasesResponse(
        case_id=case_id,
        similar_cases=[SimilarCase(**s) for s in similar],
    )