import { apiClient } from './client'

export interface InterventionEstimate {
  intervention: string
  expected_loss_usd: number
  expected_friction_cost_usd: number
  operational_cost_usd: number
  total_expected_harm_usd: number
  rank: number
}

export interface DecisionMatrixResponse {
  case_id: string
  risk_score: number
  amount: number
  interventions: InterventionEstimate[]
  recommended_intervention: string
  rationale: string
}

export async function fetchDecisionMatrix(caseId: string): Promise<DecisionMatrixResponse> {
  const response = await apiClient.get<DecisionMatrixResponse>(`/api/decisions/${caseId}/matrix`)
  return response.data
}

export interface DecisionMemoryResponse {
  case_id: string
  predicted_interventions: InterventionEstimate[]
  recommended_intervention: string
  chosen_intervention: string
  predicted_harm_for_chosen_usd: number
  outcome: string | null
  realized_harm_for_chosen_usd: number | null
  calibration_error_usd: number | null
  calibration_note: string
}

export async function fetchDecisionMemory(caseId: string): Promise<DecisionMemoryResponse> {
  const response = await apiClient.get<DecisionMemoryResponse>(`/api/decisions/${caseId}/memory`)
  return response.data
}