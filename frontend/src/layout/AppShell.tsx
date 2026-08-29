import { NavLink, Outlet } from 'react-router-dom'
import './AppShell.css'

const navItems = [
  { to: '/', label: 'Command Center', end: true },
  { to: '/investigation', label: 'Risk Investigation' },
  { to: '/decision-matrix', label: 'Decision Matrix' },
  { to: '/review', label: 'Review & Audit' },
  { to: '/evaluation', label: 'Evaluation & Regret' },
  { to: '/shadow-arena', label: 'Shadow Arena' },
]

export default function AppShell() {
  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="app-sidebar__brand">
          <span className="app-sidebar__wordmark">Verityx</span>
          <span className="app-sidebar__tagline">
            Evidence before intervention.<br />Intelligence after outcome.
          </span>
        </div>
        <hr className="ledger-rule" />
        <nav className="app-sidebar__nav">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) =>
                isActive ? 'app-sidebar__link app-sidebar__link--active' : 'app-sidebar__link'
              }
            >
              {item.label}
            </NavLink>
          ))}
        </nav>
      </aside>
      <main className="app-main">
        <Outlet />
      </main>
    </div>
  )
}