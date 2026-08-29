import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from openai import OpenAI

from copilot_context import build_case_context

router = APIRouter(prefix="/api/copilot", tags=["copilot"])

SYSTEM_PROMPT = """You are the Verityx AI Investigation Copilot, embedded in a payment risk \
decisioning platform. You help fraud analysts investigate and understand cases.

CRITICAL RULES:
- You will be given a JSON block of REAL, structured case data. Answer ONLY using this data.
- Never invent transaction details, evidence, scores, or outcomes not present in the data.
- If the data doesn't contain something needed to answer, say so plainly instead of guessing.
- You do NOT make or override the risk decision. The recommended intervention in the data was \
produced by a deterministic cost-based engine, not by you. You may explain it, but never claim \
to have decided it or suggest a different action as though it were the system's official recommendation.
- Be concise and analyst-appropriate: a few sentences or a short list, not a long essay.
- Clearly distinguish observed facts (e.g. transaction amount) from model estimates (e.g. risk score, \
expected harm) when relevant.
"""


class CopilotRequest(BaseModel):
    case_id: str
    question: str


class CopilotResponse(BaseModel):
    answer: str


@router.post("/ask", response_model=CopilotResponse)
def ask_copilot(body: CopilotRequest):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key or api_key == "your_api_key_here" or api_key == "your_openrouter_key_here":
        raise HTTPException(
            status_code=503,
            detail="AI Copilot is not configured. Add a real OPENROUTER_API_KEY to backend/.env.",
        )

    context_json = build_case_context(body.case_id)
    client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")

    try:
        completion = client.chat.completions.create(
                            model="openrouter/free",
            max_tokens=500,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Case data (JSON):\n{context_json}\n\n"
                        f"Analyst question: {body.question}"
                    ),
                },
            ],
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"AI Copilot request failed: {str(e)}")

    answer = completion.choices[0].message.content or "No response generated."
    return CopilotResponse(answer=answer)