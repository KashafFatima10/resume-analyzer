"""
routes/analyze.py
-------------------
Handles: POST /analyze/{resume_id}

Flow:
  Get full resume context from ChromaDB -> send to Groq LLM -> return structured report
"""

import traceback
from fastapi import APIRouter, HTTPException

from services.retriever import get_full_resume_context
from services.analyzer import analyze_resume

router = APIRouter()


@router.post("/analyze/{resume_id}")
async def analyze(resume_id: str):
    try:
        resume_context = get_full_resume_context(resume_id)
    except Exception:
        raise HTTPException(
            status_code=404,
            detail="Resume not found. Please upload it again.",
        )

    if not resume_context.strip():
        raise HTTPException(status_code=404, detail="No content found for this resume_id.")

    try:
        result = analyze_resume(resume_context)
    except Exception as e:
        # Print the full traceback to the server terminal so the real
        # cause (bad API key, wrong model name, rate limit, etc.) is visible.
        print("=== /analyze failed ===")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")

    return result
