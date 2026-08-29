import { apiClient } from './client'

export interface PolicyMetrics {
  precision: number
  recall: number
  f1_score: number
  decision_threshold: number
  confusion_matrix: {
    true_positive: number
    false_positive: number
    true_negative: number
    false_negative: number
  }
}

export interface CaseComparison {
  case_id: string
  champion_recommendation: string
  champion_harm_usd: number
  challenger_recommendation: string
  challenger_harm_usd: number
  recommendations_differ: boolean
}

export interface ShadowArenaResponse {
  champion_metrics: PolicyMetrics
  challenger_metrics: PolicyMetrics
  case_comparisons: CaseComparison[]
  cases_with_differing_recommendations: number
  champion_total_harm_usd: number
  challenger_total_harm_usd: number
}

export async function fetchShadowArenaComparison(): Promise<ShadowArenaResponse> {
  const res = await apiClient.get<ShadowArenaResponse>('/api/shadow-arena/compare')
  return res.data
}