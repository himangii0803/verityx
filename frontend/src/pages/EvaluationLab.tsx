import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'
import {
  fetchEvaluationMetrics,
  fetchRegretSummary,
  type EvaluationResponse,
  type RegretSummary,
} from '../api/evaluation'
import StatCard from '../components/StatCard'
import './EvaluationLab.css'

export default function EvaluationLab() {
  const [evalData, setEvalData] = useState<EvaluationResponse | null>(null)
  const [regret, setRegret] = useState<RegretSummary | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchEvaluationMetrics()
      .then(setEvalData)
      .catch(() =>
        setError("No evaluation metrics found yet. Run 'python -m ml.evaluate' in the backend, then refresh."),
      )
    fetchRegretSummary().then(setRegret).catch(() => setRegret(null))
  }, [])

  if (error) {
    return (
      <div>
        <h1>Evaluation &amp; Regret Lab</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!evalData) {
    return (
      <div>
        <h1>Evaluation &amp; Regret Lab</h1>
        <hr className="ledger-rule" />
        <p>Loading evaluation results…</p>
      </div>
    )
  }

  const { metrics, model_metadata } = evalData
  const cm = metrics.confusion_matrix

  const cmChartData = [
    { name: 'True Positive', count: cm.true_positive, fill: '#7fbb19' },
    { name: 'False Positive', count: cm.false_positive, fill: '#d463a1' },
    { name: 'True Negative', count: cm.true_negative, fill: '#6caede' },
    { name: 'False Negative', count: cm.false_negative, fill: '#a13d55' },
  ]

  return (
    <div>
      <h1>Evaluation &amp; Regret Lab</h1>
      <hr className="ledger-rule" />

      <p className="demo-flag">
        Source: {evalData.source} · {metrics.dataset}
      </p>

      <h2 className="section-heading">Held-out model performance</h2>
      <div className="stat-grid">
        <StatCard label="Precision" value={`${(metrics.precision * 100).toFixed(1)}%`} tone="positive" />
        <StatCard label="Recall" value={`${(metrics.recall * 100).toFixed(1)}%`} tone="info" />
        <StatCard label="F1 score" value={`${(metrics.f1_score * 100).toFixed(1)}%`} />
        <StatCard label="Test rows" value={metrics.test_rows.toLocaleString()} />
        <StatCard label="Decision threshold" value={String(metrics.decision_threshold)} />
      </div>

      <p className="lab-note">
        Test fraud rate in this held-out set: {(metrics.test_fraud_rate * 100).toFixed(3)}%. With such a
        rare positive class, precision and recall — not raw accuracy — are the metrics that matter here.
      </p>

      <h2 className="section-heading">Confusion matrix</h2>
      <div className="chart-card">
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={cmChartData} layout="vertical" margin={{ left: 20 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
            <XAxis type="number" tick={{ fontSize: 12 }} />
            <YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} width={110} />
            <Tooltip />
            <Bar dataKey="count" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <h2 className="section-heading">Model details</h2>
      <div className="model-details-card">
        <div><span className="autopsy-label">Model type</span><span>{model_metadata.model_type}</span></div>
        <div><span className="autopsy-label">Trained on</span><span>{model_metadata.transaction_types_included?.join(', ')}</span></div>
        <div><span className="autopsy-label">Training rows</span><span className="mono">{model_metadata.train_rows?.toLocaleString()}</span></div>
        <div><span className="autopsy-label">Features used</span><span>{model_metadata.feature_columns?.join(', ')}</span></div>
      </div>

      <h2 className="section-heading">Decision regret (resolved cases)</h2>
      {!regret || regret.resolved_case_count === 0 ? (
        <p className="empty-note">
          No cases have been resolved yet. Go to a case's Human Review page, take a decision, then confirm
          an outcome — resolved cases will appear here.
        </p>
      ) : (
        <>
          <div className="stat-grid">
            <StatCard label="Resolved cases" value={String(regret.resolved_case_count)} />
            <StatCard label="Total regret" value={`$${regret.total_regret_usd.toFixed(2)}`} tone="danger" />
            <StatCard label="Average regret" value={`$${regret.average_regret_usd.toFixed(2)}`} tone="caution" />
            <StatCard label="Zero-regret decisions" value={String(regret.zero_regret_decisions)} tone="positive" />
          </div>

          <table className="case-table">
            <thead>
              <tr>
                <th>Case</th>
                <th>Action taken</th>
                <th>Best in hindsight</th>
                <th>Outcome</th>
                <th>Regret</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {regret.cases.map((c) => (
                <tr key={c.case_id}>
                  <td className="mono">{c.case_id}</td>
                  <td>{c.actual_action}{c.was_override && ' (override)'}</td>
                  <td>{c.best_hindsight_action}</td>
                  <td>{c.outcome}</td>
                  <td className="mono">${c.regret_usd.toFixed(2)}</td>
                  <td><Link to={`/review/${c.case_id}`}>View autopsy →</Link></td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  )
}