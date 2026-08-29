import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchReviewState, submitDecision, type ReviewState } from '../api/review'
import { recordOutcome, fetchAutopsy, type AutopsyResponse } from '../api/outcomes'
import { fetchDecisionMemory, type DecisionMemoryResponse } from '../api/decisions'
import './ReviewAudit.css'

const ACTIONS = ['approve', 'verify', 'hold', 'review', 'block']
const LABELS: Record<string, string> = {
  approve: 'Approve',
  verify: 'Verify',
  hold: 'Hold',
  review: 'Review',
  block: 'Block',
}

export default function ReviewAudit() {
  const { caseId } = useParams()
  const [state, setState] = useState<ReviewState | null>(null)
  const [autopsy, setAutopsy] = useState<AutopsyResponse | null>(null)
  const [memory, setMemory] = useState<DecisionMemoryResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [selectedAction, setSelectedAction] = useState<string | null>(null)
  const [overrideReason, setOverrideReason] = useState('')
  const [submitting, setSubmitting] = useState(false)

  function load() {
    if (!caseId) return
    fetchReviewState(caseId)
      .then((s) => {
        setState(s)
        if (s.analyst_action) {
          fetchDecisionMemory(caseId).then(setMemory).catch(() => {})
        }
        if (s.outcome) {
          fetchAutopsy(caseId).then(setAutopsy).catch(() => {})
        }
      })
      .catch(() => setError(`Could not load review state for ${caseId}.`))
  }

  useEffect(() => {
    setState(null)
    setAutopsy(null)
    setMemory(null)
    setError(null)
    setSelectedAction(null)
    setOverrideReason('')
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [caseId])

  if (!caseId) {
    return (
      <div>
        <h1>Human Review &amp; Audit Trail</h1>
        <hr className="ledger-rule" />
        <p>Select a case from the Command Center to begin review.</p>
        <Link to="/">Go to Command Center →</Link>
      </div>
    )
  }

  if (error && !state) {
    return (
      <div>
        <h1>Human Review &amp; Audit Trail</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!state) {
    return (
      <div>
        <h1>Human Review &amp; Audit Trail</h1>
        <hr className="ledger-rule" />
        <p>Loading case {caseId}…</p>
      </div>
    )
  }

  async function handleSubmitDecision() {
    if (!selectedAction || !caseId || !state) return
    const isOverride = selectedAction !== state.recommended_intervention
    if (isOverride && !overrideReason.trim()) {
      setError('An override reason is required when choosing an action that differs from the recommendation.')
      return
    }
    setSubmitting(true)
    setError(null)
    try {
      await submitDecision(caseId, selectedAction, overrideReason)
      load()
    } catch {
      setError('Could not submit the decision.')
    } finally {
      setSubmitting(false)
    }
  }

  async function handleOutcome(outcome: 'fraud' | 'legitimate') {
    if (!caseId) return
    setSubmitting(true)
    setError(null)
    try {
      const result = await recordOutcome(caseId, outcome)
      setAutopsy(result)
      load()
    } catch {
      setError('Could not record the outcome. Make sure a decision has been made first.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div>
      <h1>
        Review <span className="mono">{caseId}</span>
      </h1>
      <hr className="ledger-rule" />

      {error && <p className="error-state">{error}</p>}

      {!state.analyst_action && (
        <div className="decision-panel">
          <p>
            Recommended action: <strong>{LABELS[state.recommended_intervention]}</strong>
          </p>
          <div className="action-buttons">
            {ACTIONS.map((a) => (
              <button
                key={a}
                className={
                  selectedAction === a
                    ? 'action-button action-button--selected'
                    : a === state.recommended_intervention
                    ? 'action-button action-button--recommended'
                    : 'action-button'
                }
                onClick={() => setSelectedAction(a)}
              >
                {LABELS[a]}
              </button>
            ))}
          </div>
          {selectedAction && selectedAction !== state.recommended_intervention && (
            <div className="override-reason">
              <label htmlFor="override-reason">Override reason (required)</label>
              <textarea
                id="override-reason"
                value={overrideReason}
                onChange={(e) => setOverrideReason(e.target.value)}
                placeholder="Explain why you're choosing a different action than recommended…"
              />
            </div>
          )}
          {selectedAction && (
            <button className="submit-button" disabled={submitting} onClick={handleSubmitDecision}>
              {submitting ? 'Submitting…' : `Confirm '${LABELS[selectedAction]}'`}
            </button>
          )}
        </div>
      )}

      {state.analyst_action && (
        <div className="decision-summary">
          <p>
            Analyst chose <strong>{LABELS[state.analyst_action]}</strong>
            {state.is_override && (
              <span className="override-tag">
                {' '}
                (override of recommended '{LABELS[state.recommended_intervention]}')
              </span>
            )}
          </p>
          {state.override_reason && <p className="override-reason-text">Reason: {state.override_reason}</p>}
        </div>
      )}

      {state.analyst_action && !state.outcome && (
        <div className="outcome-panel">
          <p>Record the eventual outcome once known:</p>
          <div className="action-buttons">
            <button
              className="action-button action-button--legit"
              disabled={submitting}
              onClick={() => handleOutcome('legitimate')}
            >
              Confirm Legitimate
            </button>
            <button
              className="action-button action-button--fraud"
              disabled={submitting}
              onClick={() => handleOutcome('fraud')}
            >
              Confirm Fraud
            </button>
          </div>
        </div>
      )}

      <h2 className="section-heading">Audit trail</h2>
      <ol className="audit-timeline">
        {state.audit_trail.map((e, idx) => (
          <li key={idx}>
            <span className="audit-timeline__step">{e.step}</span>
            {e.detail && <span className="audit-timeline__detail">{e.detail}</span>}
          </li>
        ))}
      </ol>

      {memory && (
        <div className="memory-panel">
          <h2 className="section-heading">Counterfactual Decision Memory</h2>
          <p className="memory-note">{memory.calibration_note}</p>
          {memory.realized_harm_for_chosen_usd !== null && (
            <div className="memory-grid">
              <div>
                <span className="autopsy-label">Predicted harm ({LABELS[memory.chosen_intervention]})</span>
                <span className="mono">${memory.predicted_harm_for_chosen_usd.toFixed(2)}</span>
              </div>
              <div>
                <span className="autopsy-label">Realized harm</span>
                <span className="mono">${memory.realized_harm_for_chosen_usd.toFixed(2)}</span>
              </div>
              <div>
                <span className="autopsy-label">Calibration error</span>
                <span className="mono">${memory.calibration_error_usd?.toFixed(2)}</span>
              </div>
            </div>
          )}
        </div>
      )}

      {autopsy && (
        <div className="autopsy-panel">
          <h2 className="section-heading">Intervention Autopsy</h2>
          <p className="autopsy-regret">{autopsy.regret.explanation}</p>
          <div className="autopsy-grid">
            <div>
              <span className="autopsy-label">Recommended</span>
              <span>{LABELS[autopsy.recommended_intervention]}</span>
            </div>
            <div>
              <span className="autopsy-label">Actual action</span>
              <span>{LABELS[autopsy.actual_action]}</span>
            </div>
            <div>
              <span className="autopsy-label">Outcome</span>
              <span>{autopsy.outcome}</span>
            </div>
            <div>
              <span className="autopsy-label">Decision regret</span>
              <span className="mono">${autopsy.regret.regret_usd.toFixed(2)}</span>
            </div>
          </div>
        </div>
      )}

      <Link className="back-link" to={`/investigation/${caseId}`}>
        ← Back to case investigation
      </Link>
    </div>
  )
}