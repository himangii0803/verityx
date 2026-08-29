import { apiClient } from './client'

export async function askCopilot(caseId: string, question: string): Promise<string> {
  const res = await apiClient.post<{ answer: string }>('/api/copilot/ask', {
    case_id: caseId,
    question,
  })
  return res.data.answer
}