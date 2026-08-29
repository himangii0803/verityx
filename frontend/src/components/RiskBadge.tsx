import './RiskBadge.css'

export default function RiskBadge({ level }: { level: 'low' | 'moderate' | 'high' }) {
  return <span className={`risk-badge risk-badge--${level}`}>{level}</span>
}