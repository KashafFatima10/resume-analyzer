"""
services/analyzer.py
----------------------
The "brain" that ties everything together:
1. Takes the resume context (from the retriever)
2. Fills in the prompt template
3. Calls the LLM (Groq)
4. Parses and validates the JSON response

This is effectively our "Resume Analyzer Agent".
"""

import os
import json
from services.llm import call_llm

PROMPT_PATH = os.path.join(os.path.dirname(__file__), "..", "prompts", "resume_prompt.txt")

SYSTEM_PROMPT = (
    "You are a precise, structured JSON-only API. You never include explanations, "
    "markdown formatting, or text outside the JSON object you are asked to produce."
)

_DEFAULT_RESULT = {
    "detected_role": "Unknown",
    "resume_score": 0,
    "ats_friendly": False,
    "strong_skills": [],
    "missing_skills": [],
    "strengths": [],
    "weaknesses": [],
    "suggestions": [],
    "interview_questions": [],
    "career_roadmap": [],
}


def _load_prompt_template() -> str:
    with open(PROMPT_PATH, "r", encoding="utf-8") as f:
        return f.read()


def analyze_resume(resume_text: str) -> dict:
    """
    Runs the full resume analysis and returns a structured dict matching
    the schema described in prompts/resume_prompt.txt.
    """
    template = _load_prompt_template()
    user_prompt = template.replace("{resume_text}", resume_text)

    raw_response = call_llm(SYSTEM_PROMPT, user_prompt, json_mode=True)

    try:
        result = json.loads(raw_response)
    except json.JSONDecodeError:
        # Fallback: try to salvage JSON if the model wrapped it in text/markdown
        cleaned = raw_response.strip().strip("```").replace("json\n", "", 1)
        try:
            result = json.loads(cleaned)
        except json.JSONDecodeError:
            result = dict(_DEFAULT_RESULT)
            result["detected_role"] = "Could not parse AI response"

    # Make sure every expected key exists, even if the model skipped one
    for key, default_value in _DEFAULT_RESULT.items():
        result.setdefault(key, default_value)

    return result
