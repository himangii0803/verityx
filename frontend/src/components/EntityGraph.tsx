import { useState } from 'react'
import type { EntityGraphResponse } from '../api/entityGraph'
import './EntityGraph.css'

const NODE_COLORS: Record<string, string> = {
  case: 'var(--color-orchid)',
  account: 'var(--color-sky)',
  merchant: 'var(--color-sugar)',
  device: 'var(--color-coffee)',
}

const WIDTH = 640
const HEIGHT = 420
const CENTER_X = WIDTH / 2
const CENTER_Y = HEIGHT / 2
const RADIUS = 160

export default function EntityGraph({ graph, focusCaseId }: { graph: EntityGraphResponse; focusCaseId: string }) {
  const [selected, setSelected] = useState<string | null>(focusCaseId)

  const otherNodes = graph.nodes.filter((n) => n.id !== focusCaseId)
  const positions: Record<string, { x: number; y: number }> = {
    [focusCaseId]: { x: CENTER_X, y: CENTER_Y },
  }
  otherNodes.forEach((n, i) => {
    const angle = (2 * Math.PI * i) / otherNodes.length - Math.PI / 2
    positions[n.id] = {
      x: CENTER_X + RADIUS * Math.cos(angle),
      y: CENTER_Y + RADIUS * Math.sin(angle),
    }
  })

  const connectedIds = new Set<string>()
  if (selected) {
    graph.edges.forEach((e) => {
      if (e.source === selected) connectedIds.add(e.target)
      if (e.target === selected) connectedIds.add(e.source)
    })
    connectedIds.add(selected)
  }

  return (
    <svg viewBox={`0 0 ${WIDTH} ${HEIGHT}`} className="entity-graph">
      {graph.edges.map((e, idx) => {
        const from = positions[e.source]
        const to = positions[e.target]
        if (!from || !to) return null
        const dimmed = selected && !(connectedIds.has(e.source) && connectedIds.has(e.target))
        return (
          <line
            key={idx}
            x1={from.x}
            y1={from.y}
            x2={to.x}
            y2={to.y}
            className={`entity-graph__edge entity-graph__edge--${e.strength}`}
            opacity={dimmed ? 0.15 : 1}
          />
        )
      })}

      {graph.nodes.map((n) => {
        const pos = positions[n.id]
        if (!pos) return null
        const dimmed = selected && !connectedIds.has(n.id)
        return (
          <g
            key={n.id}
            transform={`translate(${pos.x}, ${pos.y})`}
            className="entity-graph__node"
            opacity={dimmed ? 0.3 : 1}
            onClick={() => setSelected(n.id === selected ? focusCaseId : n.id)}
          >
            <circle r={n.id === focusCaseId ? 26 : 20} fill={NODE_COLORS[n.type]} />
            <text textAnchor="middle" dy="4" className="entity-graph__node-icon">
              {n.type === 'case' ? '⬢' : n.type === 'account' ? '◐' : n.type === 'merchant' ? '▣' : '◈'}
            </text>
            <text textAnchor="middle" dy={n.id === focusCaseId ? 42 : 36} className="entity-graph__label">
              {n.label}
            </text>
          </g>
        )
      })}
    </svg>
  )
}