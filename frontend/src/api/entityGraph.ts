import { apiClient } from './client'

export interface EntityNode {
  id: string
  type: 'case' | 'account' | 'merchant' | 'device'
  label: string
}

export interface EntityEdge {
  source: string
  target: string
  relationship: string
  strength: 'strong' | 'weak'
}

export interface EntityGraphResponse {
  case_id: string
  nodes: EntityNode[]
  edges: EntityEdge[]
}

export async function fetchEntityGraph(caseId: string): Promise<EntityGraphResponse> {
  const res = await apiClient.get<EntityGraphResponse>(`/api/entity-graph/${caseId}`)
  return res.data
}