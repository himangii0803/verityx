# Verityx

**AI-powered payment risk decisioning and intervention intelligence platform.**

*Evidence before intervention. Intelligence after outcome.*

Verityx goes beyond traditional fraud scoring. Instead of only asking "is this
transaction risky?", it asks: given a specific class of potential loss, what is
the *least harmful intervention* — Approve, Verify, Hold, Review, or Block —
that minimizes expected total harm, balancing fraud loss, false-positive cost,
customer friction, and operational cost?

## Core features

- **Verityx Decision Matrix** — counterfactual comparison of all five interventions with a transparent, formula-based cost model
- **Why Not? Engine** — evidence for intervention, evidence against, and missing/uncertain evidence, sourced from real structured case data
- **Human-in-the-loop review** — analysts can accept or override the recommended action (with a required reason for overrides), with a full audit trail
- **Decision Regret Monitor & Intervention Autopsy** — post-outcome analysis of whether the chosen action was correct in hindsight
- **Counterfactual Decision Memory** — stores the simulator's predictions at decision time and checks their calibration once an outcome is known
- **Entity Relationship Graph** — dataset-derived connections between cases, accounts, merchants, and devices
- **Shadow Arena** — champion vs. challenger policy comparison, evaluated on the same held-out data, without affecting real decisions
- **AI Investigation Copilot** — grounded strictly in real backend data via tool-style context injection; explains and investigates, never decides
- **Similar historical case retrieval** — feature-based similarity, not arbitrary
- **Evaluation & Regret Lab** — real, honestly computed precision/recall/F1/confusion matrix on a held-out test set

## Tech stack

- **Frontend:** React + TypeScript + Vite, React Router, Recharts, custom SVG for the entity graph
- **Backend:** Python + FastAPI
- **ML:** scikit-learn (RandomForestClassifier), trained and evaluated on [PaySim](https://www.kaggle.com/datasets/ealaxi/paysim1) — a synthetic mobile-money-transfer fraud dataset. Scoped to `TRANSFER`/`CASH_OUT` transactions (the only types that carry fraud labels in this dataset).
- **AI layer:** OpenRouter (OpenAI-compatible API), used only for the Investigation Copilot's natural-language explanations — never for the core risk decision, which is entirely deterministic.
- **State:** Case decisions/outcomes/audit trail currently live in an in-memory store (`backend/store.py`) for local development — this resets on backend restart. Migrating to PostgreSQL is a natural next step (the schema and access patterns are already isolated in `store.py`, so this is a contained change).

## Important honesty notes

- All dashboard/demo cases (`CASE-1001` through `CASE-1005`) use **seeded, clearly-labeled synthetic demo data** (`backend/seed_data.py`) — this is separate from the real ML model, which is trained and evaluated on real PaySim data with a strict time-based train/val/test split to avoid leakage.
- The `/api/evaluation/metrics` endpoint only ever returns numbers computed by `python -m ml.evaluate` — nothing in this project hardcodes performance figures.
- Cost-model constants (`backend/costs.py`) are transparent, configurable assumptions meant to demonstrate a decision framework — not claimed to be empirically precise dollar values.

## Running locally

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
# Copy .env.example to .env and fill in OPENROUTER_API_KEY
uvicorn main:app --reload --port 8000
```

### Train the model (one-time, before first run)
```bash
# Download PS_20174392719_1491204439457_log.csv from
# https://www.kaggle.com/datasets/ealaxi/paysim1, rename to paysim.csv,
# place at backend/ml/data/paysim.csv
python -m ml.train
python -m ml.evaluate
python -m ml.evaluate_challenger
```

### Frontend
```bash
cd frontend
npm install
# Copy .env.example to .env (defaults should work locally)
npm run dev
```

Then open `http://localhost:5173`.

## Project structure

```
verityx/
  backend/
    routers/          API route handlers, one file per feature area
    ml/                Feature engineering, training, evaluation scripts
    costs.py           Transparent cost/harm model
    store.py           In-memory case decision/audit state
    seed_data.py        Labeled demo data
    similarity.py       Similar-case retrieval logic
    copilot_context.py  Assembles real case data for the AI Copilot
  frontend/
    src/
      pages/           One file per major screen
      components/      Shared UI (StatCard, RiskBadge, EntityGraph, CopilotPanel)
      api/              Typed API clients
      layout/           App shell (sidebar navigation)
      styles/           Design tokens (color palette, typography)
```