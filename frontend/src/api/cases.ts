import { apiClient } from './client'

export interface Signal {
  name: string
  detail: string
}

export interface CaseDetail {
  id: string
  merchant: string
  amount: number
  risk_level: 'low' | 'moderate' | 'high'
  risk_score: number
  status: string
  created_at: string
  signals: Signal[]
  evidence_for_intervention: string[]
  evidence_against_intervention: string[]
  evidence_missing: string[]
}

export async function fetchCaseDetail(caseId: string): Promise<CaseDetail> {
  const response = await apiClient.get<CaseDetail>(`/api/cases/${caseId}`)
  return response.data
}

export interface SimilarCase {
  case_id: string
  merchant: string
  amount: number
  risk_level: 'low' | 'moderate' | 'high'
  risk_score: number
  status: string
  similarity_basis: string[]
}

export interface SimilarCasesResponse {
  case_id: string
  similar_cases: SimilarCase[]
}

export async function fetchSimilarCases(caseId: string): Promise<SimilarCasesResponse> {
  const response = await apiClient.get<SimilarCasesResponse>(`/api/cases/${caseId}/similar`)
  return response.data
}