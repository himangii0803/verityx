import { useState } from 'react'
import { askCopilot } from '../api/copilot'
import './CopilotPanel.css'

interface Message {
  role: 'user' | 'assistant'
  text: string
}

const SUGGESTED_QUESTIONS = [
  'Why was this transaction flagged?',
  'Why not just block it?',
  'What evidence argues against blocking?',
  'Summarise this case.',
]

export default function CopilotPanel({ caseId }: { caseId: string }) {
  const [open, setOpen] = useState(false)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  async function send(question: string) {
    if (!question.trim()) return
    setMessages((m) => [...m, { role: 'user', text: question }])
    setInput('')
    setLoading(true)
    setError(null)
    try {
      const answer = await askCopilot(caseId, question)
      setMessages((m) => [...m, { role: 'assistant', text: answer }])
    } catch (err: any) {
      const backendMessage = err?.response?.data?.detail
      setError(backendMessage || `Request failed: ${err?.message || 'unknown error'}`)
    } finally {
      setLoading(false)
    }
  }

  if (!open) {
    return (
      <button className="copilot-toggle" onClick={() => setOpen(true)}>
        Ask AI Copilot
      </button>
    )
  }

  return (
    <div className="copilot-panel">
      <div className="copilot-panel__header">
        <span>AI Investigation Copilot</span>
        <button className="copilot-panel__close" onClick={() => setOpen(false)}>×</button>
      </div>

      <div className="copilot-panel__body">
        {messages.length === 0 && (
          <div className="copilot-suggestions">
            {SUGGESTED_QUESTIONS.map((q) => (
              <button key={q} className="copilot-suggestion" onClick={() => send(q)}>
                {q}
              </button>
            ))}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`copilot-message copilot-message--${m.role}`}>
            {m.text}
          </div>
        ))}
        {loading && <div className="copilot-message copilot-message--assistant">Thinking…</div>}
        {error && <p className="error-state">{error}</p>}
      </div>

      <div className="copilot-panel__input">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && send(input)}
          placeholder="Ask about this case…"
        />
        <button onClick={() => send(input)} disabled={loading}>Send</button>
      </div>
    </div>
  )
}