import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchDecisionMatrix, type DecisionMatrixResponse } from '../api/decisions'
import './DecisionMatrix.css'

const INTERVENTION_LABELS: Record<string, string> = {
  approve: 'Approve',
  verify: 'Verify',
  hold: 'Hold',
  review: 'Review',
  block: 'Block',
}

export default function DecisionMatrix() {
  const { caseId } = useParams()
  const [matrix, setMatrix] = useState<DecisionMatrixResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!caseId) return
    setMatrix(null)
    setError(null)
    fetchDecisionMatrix(caseId)
      .then(setMatrix)
      .catch(() => setError(`Could not load the decision matrix for ${caseId}.`))
  }, [caseId])

  if (!caseId) {
    return (
      <div>
        <h1>Verityx Decision Matrix</h1>
        <hr className="ledger-rule" />
        <p>Open a case from the Command Center, then view its Decision Matrix.</p>
        <Link to="/">Go to Command Center →</Link>
      </div>
    )
  }

  if (error) {
    return (
      <div>
        <h1>Verityx Decision Matrix</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!matrix) {
    return (
      <div>
        <h1>Verityx Decision Matrix</h1>
        <hr className="ledger-rule" />
        <p>Simulating interventions for {caseId}…</p>
      </div>
    )
  }

  const maxHarm = Math.max(...matrix.interventions.map((i) => i.total_expected_harm_usd), 0.01)

  return (
    <div>
      <h1>
        Decision Matrix <span className="mono">{matrix.case_id}</span>
      </h1>
      <hr className="ledger-rule" />

      <p className="matrix-context">
        Transaction amount <span className="mono">${matrix.amount.toFixed(2)}</span> · risk score{' '}
        <span className="mono">{matrix.risk_score.toFixed(2)}</span>
      </p>

      <div className="recommendation-banner">
        <span className="recommendation-banner__label">Recommended intervention</span>
        <span className="recommendation-banner__action">
          {INTERVENTION_LABELS[matrix.recommended_intervention]}
        </span>
        <p className="recommendation-banner__rationale">{matrix.rationale}</p>
      </div>

      <table className="matrix-table">
        <thead>
          <tr>
            <th>Intervention</th>
            <th>Expected loss</th>
            <th>Friction cost</th>
            <th>Ops cost</th>
            <th>Total expected harm</th>
          </tr>
        </thead>
        <tbody>
          {matrix.interventions.map((i) => (
            <tr
              key={i.intervention}
              className={i.intervention === matrix.recommended_intervention ? 'matrix-row--recommended' : ''}
            >
              <td>
                {i.rank === 1 && <span className="rank-star">★</span>}
                {INTERVENTION_LABELS[i.intervention]}
              </td>
              <td className="mono">${i.expected_loss_usd.toFixed(2)}</td>
              <td className="mono">${i.expected_friction_cost_usd.toFixed(2)}</td>
              <td className="mono">${i.operational_cost_usd.toFixed(2)}</td>
              <td className="mono matrix-table__total">
                <div className="harm-bar-wrap">
                  <div
                    className="harm-bar"
                    style={{ width: `${(i.total_expected_harm_usd / maxHarm) * 100}%` }}
                  />
                  <span>${i.total_expected_harm_usd.toFixed(2)}</span>
                </div>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      <p className="matrix-footnote">
        Estimates use a transparent, formula-based cost model (expected fraud loss + expected
        customer-friction cost + operational cost). Assumptions are configurable and documented in
        the backend — this is a decision-support estimate, not a claim of certainty.
      </p>

      <Link className="back-link" to={`/investigation/${matrix.case_id}`}>
        ← Back to case investigation
      </Link>
    </div>
  )
}