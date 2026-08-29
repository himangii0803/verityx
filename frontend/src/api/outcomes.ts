import { apiClient } from './client'
import type { AuditEntry } from './review'

export interface RegretResult {
  actual_action: string
  actual_harm_usd: number
  best_hindsight_action: string
  best_hindsight_harm_usd: number
  regret_usd: number
  explanation: string
}

export interface AutopsySignal {
  name: string
  detail: string
}

export interface AutopsyResponse {
  case_id: string
  merchant: string
  amount: number
  risk_score: number
  signals: AutopsySignal[]
  evidence_for_intervention: string[]
  evidence_against_intervention: string[]
  evidence_missing: string[]
  recommended_intervention: string
  actual_action: string
  is_override: boolean
  override_reason: string | null
  outcome: string
  regret: RegretResult
  audit_trail: AuditEntry[]
}

export async function recordOutcome(
  caseId: string,
  outcome: 'fraud' | 'legitimate',
): Promise<AutopsyResponse> {
  const res = await apiClient.post<AutopsyResponse>(`/api/outcomes/${caseId}`, { outcome })
  return res.data
}

export async function fetchAutopsy(caseId: string): Promise<AutopsyResponse> {
  const res = await apiClient.get<AutopsyResponse>(`/api/outcomes/${caseId}/autopsy`)
  return res.data
}