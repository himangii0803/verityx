import { apiClient } from './client'

export interface AuditEntry {
  step: string
  detail: string | null
  timestamp: string
}

export interface ReviewState {
  case_id: string
  recommended_intervention: string
  analyst_action: string | null
  is_override: boolean | null
  override_reason: string | null
  decided_at: string | null
  outcome: string | null
  outcome_recorded_at: string | null
  audit_trail: AuditEntry[]
}

export async function fetchReviewState(caseId: string): Promise<ReviewState> {
  const res = await apiClient.get<ReviewState>(`/api/review/${caseId}`)
  return res.data
}

export async function submitDecision(
  caseId: string,
  action: string,
  overrideReason?: string,
): Promise<ReviewState> {
  const res = await apiClient.post<ReviewState>(`/api/review/${caseId}/act`, {
    action,
    override_reason: overrideReason || null,
  })
  return res.data
}