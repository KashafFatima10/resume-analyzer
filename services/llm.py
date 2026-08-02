"""
services/llm.py
----------------
Wraps calls to Groq's LLM API (free tier available at console.groq.com).
Groq is used here because it's extremely fast and has a generous free tier.
"""

import os
import json
from groq import Groq

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

_client = None


def get_groq_client() -> Groq:
    global _client
    if _client is None:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GROQ_API_KEY not set. Get a free key at https://console.groq.com/keys "
                "and add it to your .env file."
            )
        _client = Groq(api_key=api_key)
    return _client


def call_llm(system_prompt: str, user_prompt: str, json_mode: bool = True) -> str:
    """
    Sends a system + user prompt to Groq and returns the raw text response.

    Args:
        system_prompt: instructions describing the LLM's role/behavior
        user_prompt: the actual content/question for this request
        json_mode: if True, asks Groq to return valid JSON only

    Returns:
        The model's text response (string). If json_mode=True, this
        should be a JSON string ready for json.loads().
    """
    client = get_groq_client()

    kwargs = {}
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=2000,
        **kwargs,
    )

    return response.choices[0].message.content
