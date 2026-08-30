from dotenv import load_dotenv
load_dotenv(override=True)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

from routers import dashboard, cases, evaluation, decisions, review, outcomes, entity_graph, shadow_arena, copilot

app = FastAPI(title="Verityx API")

app.add_middleware(
    CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "https://verityx.onrender.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(dashboard.router)
app.include_router(cases.router)
app.include_router(evaluation.router)
app.include_router(decisions.router)
app.include_router(review.router)
app.include_router(outcomes.router)
app.include_router(entity_graph.router)
app.include_router(shadow_arena.router)
app.include_router(copilot.router)


@app.get("/")
def read_root():
    return {"service": "Verityx API", "status": "ok"}


@app.get("/api/health")
def health_check():
    return {"status": "healthy"}


@app.get("/api/config-check")
def config_check():
    return {
        "environment": os.getenv("ENVIRONMENT"),
        "database_url_set": os.getenv("DATABASE_URL") is not None,
        "openrouter_key_set": os.getenv("OPENROUTER_API_KEY") is not None,
    }