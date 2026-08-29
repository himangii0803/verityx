import { apiClient } from './client'

export interface CaseSummary {
  id: string
  merchant: string
  amount: number
  risk_level: 'low' | 'moderate' | 'high'
  risk_score: number
  status: string
  created_at: string
}

export interface ModelStatus {
  trained: boolean
  message: string
}

export interface DashboardSummary {
  data_source: 'demo_seed'
  open_cases_count: number
  high_risk_count: number
  cases_needing_review: number
  exposure_at_risk_usd: number
  estimated_review_cost_usd: number
  model_status: ModelStatus
  recent_cases: CaseSummary[]
}

export async function fetchDashboardSummary(): Promise<DashboardSummary> {
  const response = await apiClient.get<DashboardSummary>('/api/dashboard/summary')
  return response.data
}