import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { fetchDashboardSummary, type DashboardSummary } from '../api/dashboard'
import StatCard from '../components/StatCard'
import RiskBadge from '../components/RiskBadge'
import './CommandCenter.css'

export default function CommandCenter() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetchDashboardSummary()
      .then(setSummary)
      .catch(() => setError('Could not reach the Verityx API. Is the backend running on port 8000?'))
  }, [])

  if (error) {
    return (
      <div>
        <h1>Command Center</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!summary) {
    return (
      <div>
        <h1>Command Center</h1>
        <hr className="ledger-rule" />
        <p>Loading current risk activity…</p>
      </div>
    )
  }

  return (
    <div>
      <h1>Command Center</h1>
      <hr className="ledger-rule" />

      <p className="demo-flag">Showing seeded demo data ({summary.data_source})</p>

      <div className="stat-grid">
        <StatCard label="Open cases" value={String(summary.open_cases_count)} />
        <StatCard label="High-risk cases" value={String(summary.high_risk_count)} tone="danger" />
        <StatCard label="Needs review" value={String(summary.cases_needing_review)} tone="caution" />
        <StatCard
          label="Exposure at risk"
          value={`$${summary.exposure_at_risk_usd.toFixed(2)}`}
          tone="info"
        />
        <StatCard
          label="Est. review cost"
          value={`$${summary.estimated_review_cost_usd.toFixed(2)}`}
        />
      </div>

      <div className="model-status-card">
        <strong>Risk model status:</strong> {summary.model_status.message}
      </div>

      <h2 className="section-heading">Recent cases</h2>
      <table className="case-table">
        <thead>
          <tr>
            <th>Case</th>
            <th>Merchant</th>
            <th>Amount</th>
            <th>Risk</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {summary.recent_cases.map((c) => (
            <tr key={c.id}>
            <td className="mono">
             <Link to={`/investigation/${c.id}`}>{c.id}</Link>
  </td>
              <td>{c.merchant}</td>
              <td className="mono">${c.amount.toFixed(2)}</td>
              <td><RiskBadge level={c.risk_level} /></td>
              <td>{c.status.replace('_', ' ')}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}