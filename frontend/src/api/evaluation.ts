import { apiClient } from './client'

export interface ConfusionMatrix {
  true_positive: number
  false_positive: number
  true_negative: number
  false_negative: number
}

export interface EvaluationMetrics {
  evaluated_at: string
  dataset: string
  test_rows: number
  test_fraud_rate: number
  decision_threshold: number
  precision: number
  recall: number
  f1_score: number
  confusion_matrix: ConfusionMatrix
}

export interface ModelMetadata {
  trained_at: string
  dataset: string
  transaction_types_included: string[]
  feature_columns: string[]
  train_rows: number
  val_rows: number
  model_type: string
}

export interface EvaluationResponse {
  source: string
  metrics: EvaluationMetrics
  model_metadata: ModelMetadata
}

export interface RegretCase {
  case_id: string
  merchant: string
  actual_action: string
  best_hindsight_action: string
  regret_usd: number
  outcome: string
  was_override: boolean
}

export interface RegretSummary {
  resolved_case_count: number
  total_regret_usd: number
  average_regret_usd: number
  zero_regret_decisions: number
  cases: RegretCase[]
}

export async function fetchEvaluationMetrics(): Promise<EvaluationResponse> {
  const res = await apiClient.get<EvaluationResponse>('/api/evaluation/metrics')
  return res.data
}

export async function fetchRegretSummary(): Promise<RegretSummary> {
  const res = await apiClient.get<RegretSummary>('/api/evaluation/regret-summary')
  return res.data
}