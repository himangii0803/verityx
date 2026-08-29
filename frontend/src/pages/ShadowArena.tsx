import { useEffect, useState } from 'react'
import { fetchShadowArenaComparison, type ShadowArenaResponse } from '../api/shadowArena'
import './ShadowArena.css'

function MetricsCard({ title, tone, m }: { title: string; tone: 'champion' | 'challenger'; m: ShadowArenaResponse['champion_metrics'] }) {
  return (
    <div className={`policy-card policy-card--${tone}`}>
      <span className="policy-card__title">{title}</span>
      <div className="policy-card__row"><span>Precision</span><span className="mono">{(m.precision * 100).toFixed(1)}%</span></div>
      <div className="policy-card__row"><span>Recall</span><span className="mono">{(m.recall * 100).toFixed(1)}%</span></div>
      <div className="policy-card__row"><span>F1</span><span className="mono">{(m.f1_score * 100).toFixed(1)}%</span></div>
      <div className="policy-card__row"><span>Threshold</span><span className="mono">{m.decision_threshold}</span></div>
      <div className="policy-card__row"><span>False positives</span><span className="mono">{m.confusion_matrix.false_positive}</span></div>
      <div className="policy-card__row"><span>False negatives</span><span className="mono">{m.confusion_matrix.false_negative}</span></div>
    </div>
  )
}

export default function ShadowArena() {
  const [data, setData] = useState<ShadowArenaResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchShadowArenaComparison()
      .then(setData)
      .catch(() =>
        setError(
          'Could not load Shadow Arena data. Make sure both python -m ml.evaluate and python -m ml.evaluate_challenger have been run.',
        ),
      )
  }, [])

  if (error) {
    return (
      <div>
        <h1>Shadow Arena</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!data) {
    return (
      <div>
        <h1>Shadow Arena</h1>
        <hr className="ledger-rule" />
        <p>Loading comparison…</p>
      </div>
    )
  }

  return (
    <div>
      <h1>Shadow Arena</h1>
      <hr className="ledger-rule" />
      <p className="matrix-context">
        Champion = currently active strategy. Challenger = experimental strategy, running silently — it does
        not affect real decisions.
      </p>

      <div className="policy-grid">
        <MetricsCard title="Champion" tone="champion" m={data.champion_metrics} />
        <MetricsCard title="Challenger" tone="challenger" m={data.challenger_metrics} />
      </div>

      <div className="harm-summary">
        <div>
          <span className="autopsy-label">Champion total harm (demo cases)</span>
          <span className="mono">${data.champion_total_harm_usd.toFixed(2)}</span>
        </div>
        <div>
          <span className="autopsy-label">Challenger total harm (demo cases)</span>
          <span className="mono">${data.challenger_total_harm_usd.toFixed(2)}</span>
        </div>
        <div>
          <span className="autopsy-label">Cases with differing recommendations</span>
          <span className="mono">{data.cases_with_differing_recommendations}</span>
        </div>
      </div>

      <h2 className="section-heading">Per-case recommendation comparison</h2>
      <table className="case-table">
        <thead>
          <tr>
            <th>Case</th>
            <th>Champion action</th>
            <th>Champion harm</th>
            <th>Challenger action</th>
            <th>Challenger harm</th>
          </tr>
        </thead>
        <tbody>
          {data.case_comparisons.map((c) => (
            <tr key={c.case_id} className={c.recommendations_differ ? 'matrix-row--recommended' : ''}>
              <td className="mono">{c.case_id}</td>
              <td>{c.champion_recommendation}</td>
              <td className="mono">${c.champion_harm_usd.toFixed(2)}</td>
              <td>{c.challenger_recommendation}</td>
              <td className="mono">${c.challenger_harm_usd.toFixed(2)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="matrix-footnote">
        Rows highlighted in green show cases where Champion and Challenger disagree on the recommended
        action — these are the cases worth an analyst's attention before trusting the Challenger.
      </p>
    </div>
  )
}