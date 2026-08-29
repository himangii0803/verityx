import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import './index.css'
import AppShell from './layout/AppShell'
import CommandCenter from './pages/CommandCenter'
import Investigation from './pages/Investigation'
import DecisionMatrix from './pages/DecisionMatrix'
import ReviewAudit from './pages/ReviewAudit'
import EvaluationLab from './pages/EvaluationLab'
import ShadowArena from './pages/ShadowArena'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route element={<AppShell />}>
          <Route path="/" element={<CommandCenter />} />
          <Route path="/investigation" element={<Investigation />} />
          <Route path="/investigation/:caseId" element={<Investigation />} />
          <Route path="/decision-matrix" element={<DecisionMatrix />} />
          <Route path="/decision-matrix/:caseId" element={<DecisionMatrix />} />
          <Route path="/review" element={<ReviewAudit />} />
          <Route path="/review/:caseId" element={<ReviewAudit />} />  
          <Route path="/evaluation" element={<EvaluationLab />} />
          <Route path="/shadow-arena" element={<ShadowArena />} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)