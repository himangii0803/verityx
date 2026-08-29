from pydantic import BaseModel
from typing import Literal


class CaseSummary(BaseModel):
    id: str
    merchant: str
    amount: float
    risk_level: Literal["low", "moderate", "high"]
    risk_score: float
    status: str
    created_at: str


class ModelStatus(BaseModel):
    trained: bool
    message: str


class DashboardSummary(BaseModel):
    data_source: Literal["demo_seed"]
    open_cases_count: int
    high_risk_count: int
    cases_needing_review: int
    exposure_at_risk_usd: float
    estimated_review_cost_usd: float
    model_status: ModelStatus
    recent_cases: list[CaseSummary]

class Signal(BaseModel):
    name: str
    detail: str


class CaseDetail(BaseModel):
    id: str
    merchant: str
    amount: float
    risk_level: Literal["low", "moderate", "high"]
    risk_score: float
    status: str
    created_at: str
    signals: list[Signal]
    evidence_for_intervention: list[str]
    evidence_against_intervention: list[str]
    evidence_missing: list[str]

class InterventionEstimate(BaseModel):
    intervention: str
    expected_loss_usd: float
    expected_friction_cost_usd: float
    operational_cost_usd: float
    total_expected_harm_usd: float
    rank: int


class DecisionMatrixResponse(BaseModel):
    case_id: str
    risk_score: float
    amount: float
    interventions: list[InterventionEstimate]
    recommended_intervention: str
    rationale: str

class AuditEntry(BaseModel):
    step: str
    detail: str | None = None
    timestamp: str


class ReviewState(BaseModel):
    case_id: str
    recommended_intervention: str
    analyst_action: str | None
    is_override: bool | None
    override_reason: str | None
    decided_at: str | None
    outcome: str | None
    outcome_recorded_at: str | None
    audit_trail: list[AuditEntry]


class DecisionActionRequest(BaseModel):
    action: str
    override_reason: str | None = None


class OutcomeRequest(BaseModel):
    outcome: str  # "fraud" or "legitimate"


class RegretResult(BaseModel):
    actual_action: str
    actual_harm_usd: float
    best_hindsight_action: str
    best_hindsight_harm_usd: float
    regret_usd: float
    explanation: str


class AutopsyResponse(BaseModel):
    case_id: str
    merchant: str
    amount: float
    risk_score: float
    signals: list[Signal]
    evidence_for_intervention: list[str]
    evidence_against_intervention: list[str]
    evidence_missing: list[str]
    recommended_intervention: str
    actual_action: str
    is_override: bool
    override_reason: str | None
    outcome: str
    regret: RegretResult
    audit_trail: list[AuditEntry]

class DecisionMemoryResponse(BaseModel):
    case_id: str
    predicted_interventions: list[InterventionEstimate]
    recommended_intervention: str
    chosen_intervention: str
    predicted_harm_for_chosen_usd: float
    outcome: str | None
    realized_harm_for_chosen_usd: float | None
    calibration_error_usd: float | None
    calibration_note: str

class EntityNode(BaseModel):
    id: str
    type: Literal["case", "account", "merchant", "device"]
    label: str


class EntityEdge(BaseModel):
    source: str
    target: str
    relationship: str
    strength: Literal["strong", "weak"]


class EntityGraphResponse(BaseModel):
    case_id: str
    nodes: list[EntityNode]
    edges: list[EntityEdge]

class PolicyMetrics(BaseModel):
    precision: float
    recall: float
    f1_score: float
    decision_threshold: float
    confusion_matrix: dict


class CaseComparison(BaseModel):
    case_id: str
    champion_recommendation: str
    champion_harm_usd: float
    challenger_recommendation: str
    challenger_harm_usd: float
    recommendations_differ: bool


class ShadowArenaResponse(BaseModel):
    champion_metrics: PolicyMetrics
    challenger_metrics: PolicyMetrics
    case_comparisons: list[CaseComparison]
    cases_with_differing_recommendations: int
    champion_total_harm_usd: float
    challenger_total_harm_usd: float

class SimilarCase(BaseModel):
    case_id: str
    merchant: str
    amount: float
    risk_level: Literal["low", "moderate", "high"]
    risk_score: float
    status: str
    similarity_basis: list[str]


class SimilarCasesResponse(BaseModel):
    case_id: str
    similar_cases: list[SimilarCase]