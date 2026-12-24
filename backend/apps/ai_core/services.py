"""Honest AI Core service adapter (strictly marks simulated responses until live keys configured)."""
from __future__ import annotations

from .models import AIUsageLog


def generate_text_response(module_name: str, prompt: str, *, language: str = "hi", level: str = "beginner") -> dict:
    # Live LLM providers are not connected yet; return clearly labelled deterministic mock response
    reply = (
        f"[SIMULATED / MOCK AI RESPONSE — live provider not configured] "
        f"Level={level}, Lang={language}. Received prompt: {prompt[:160]}"
    )
    AIUsageLog.objects.create(
        module_name=module_name,
        model_name="mock-local-adapter",
        prompt_tokens=len(prompt.split()),
        completion_tokens=len(reply.split()),
        is_simulated=True,
    )
    return {
        "text": reply,
        "model_name": "mock-local-adapter",
        "is_simulated": True,
        "citations": [],
    }
