import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { fetchCaseDetail, fetchSimilarCases, type CaseDetail, type SimilarCase } from '../api/cases'
import { fetchEntityGraph, type EntityGraphResponse } from '../api/entityGraph'
import RiskBadge from '../components/RiskBadge'
import EntityGraph from '../components/EntityGraph'
import CopilotPanel from '../components/CopilotPanel'
import './Investigation.css'

export default function Investigation() {
  const { caseId } = useParams()
  const [caseDetail, setCaseDetail] = useState<CaseDetail | null>(null)
  const [entityGraph, setEntityGraph] = useState<EntityGraphResponse | null>(null)
  const [similarCases, setSimilarCases] = useState<SimilarCase[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!caseId) return
    setCaseDetail(null)
    setError(null)
    setEntityGraph(null)
    setSimilarCases([])
    fetchCaseDetail(caseId)
      .then(setCaseDetail)
      .catch(() => setError(`Could not load ${caseId}. It may not exist, or the backend may be unreachable.`))
    fetchEntityGraph(caseId)
      .then(setEntityGraph)
      .catch(() => setEntityGraph(null)) // no graph data for this case — fine, section just won't render
    fetchSimilarCases(caseId)
      .then((r) => setSimilarCases(r.similar_cases))
      .catch(() => setSimilarCases([]))
  }, [caseId])

  if (!caseId) {
    return (
      <div>
        <h1>Risk Investigation</h1>
        <hr className="ledger-rule" />
        <p>Select a case from the Command Center to begin an investigation.</p>
        <Link to="/">Go to Command Center →</Link>
      </div>
    )
  }

  if (error) {
    return (
      <div>
        <h1>Risk Investigation</h1>
        <hr className="ledger-rule" />
        <p className="error-state">{error}</p>
      </div>
    )
  }

  if (!caseDetail) {
    return (
      <div>
        <h1>Risk Investigation</h1>
        <hr className="ledger-rule" />
        <p>Loading case {caseId}…</p>
      </div>
    )
  }

  return (
    <div>
      <h1>
        Case <span className="mono">{caseDetail.id}</span>
      </h1>
      <hr className="ledger-rule" />

      <div className="case-header">
        <div>
          <div className="case-header__merchant">{caseDetail.merchant}</div>
          <div className="case-header__amount mono">${caseDetail.amount.toFixed(2)}</div>
        </div>
        <div className="case-header__meta">
          <RiskBadge level={caseDetail.risk_level} />
          <span className="mono case-header__score">score {caseDetail.risk_score.toFixed(2)}</span>
          <span className="case-header__status">{caseDetail.status.replace('_', ' ')}</span>
        </div>
      </div>

      <h2 className="section-heading">Signals detected</h2>
      {caseDetail.signals.length === 0 ? (
        <p className="empty-note">No notable signals were detected for this case.</p>
      ) : (
        <ul className="signal-list">
          {caseDetail.signals.map((s) => (
            <li key={s.name}>
              <strong>{s.name}</strong> — {s.detail}
            </li>
          ))}
        </ul>
      )}

      <h2 className="section-heading">Why Not? Engine</h2>
      <div className="evidence-grid">
        <div className="evidence-column evidence-column--for">
          <h3>Evidence for intervention</h3>
          {caseDetail.evidence_for_intervention.length === 0 ? (
            <p className="empty-note">None identified.</p>
          ) : (
            <ul>
              {caseDetail.evidence_for_intervention.map((e) => (
                <li key={e}>{e}</li>
              ))}
            </ul>
          )}
        </div>
        <div className="evidence-column evidence-column--against">
          <h3>Evidence against strong intervention</h3>
          {caseDetail.evidence_against_intervention.length === 0 ? (
            <p className="empty-note">None identified.</p>
          ) : (
            <ul>
              {caseDetail.evidence_against_intervention.map((e) => (
                <li key={e}>{e}</li>
              ))}
            </ul>
          )}
        </div>
        <div className="evidence-column evidence-column--missing">
          <h3>Missing / uncertain evidence</h3>
          {caseDetail.evidence_missing.length === 0 ? (
            <p className="empty-note">Nothing flagged as missing.</p>
          ) : (
            <ul>
              {caseDetail.evidence_missing.map((e) => (
                <li key={e}>{e}</li>
              ))}
            </ul>
          )}
        </div>
      </div>

      {similarCases.length > 0 && (
        <>
          <h2 className="section-heading">Similar historical cases</h2>
          <div className="similar-cases-grid">
            {similarCases.map((s) => (
              <Link key={s.case_id} to={`/investigation/${s.case_id}`} className="similar-case-card">
                <div className="similar-case-card__header">
                  <span className="mono">{s.case_id}</span>
                  <RiskBadge level={s.risk_level} />
                </div>
                <div className="similar-case-card__merchant">{s.merchant}</div>
                <div className="similar-case-card__amount mono">${s.amount.toFixed(2)}</div>
                <div className="similar-case-card__status">{s.status.replace('_', ' ')}</div>
                <div className="similar-case-card__basis">
                  {s.similarity_basis.join(' · ')}
                </div>
              </Link>
            ))}
          </div>
        </>
      )}

      {entityGraph && (
        <>
          <h2 className="section-heading">Entity Relationship Graph</h2>
          <EntityGraph graph={entityGraph} focusCaseId={caseDetail.id} />
          <p className="matrix-footnote">
            Click a node to focus its connections. Dashed lines indicate weak/suspicious relationships;
            solid lines indicate strong, well-established relationships.
          </p>
        </>
      )}

      <div className="next-steps">
        <Link className="next-steps__link" to={`/decision-matrix/${caseDetail.id}`}>
          Open Decision Matrix →
        </Link>
        <Link className="next-steps__link" to={`/review/${caseDetail.id}`}>
          Human Review &amp; Audit →
        </Link>
      </div>

      <CopilotPanel caseId={caseDetail.id} />
    </div>
  )
}