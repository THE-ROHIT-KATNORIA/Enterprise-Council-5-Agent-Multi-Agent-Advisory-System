"""Shared environment normalization for Google Gemini AI Studio."""

import os

DEFAULT_GEMINI_MODEL = "gemini/gemini-3.5-flash-lite"


def configure_gemini_env() -> str:
    """Normalize Gemini AI Studio API key and MODEL env vars for CrewAI/LiteLLM."""
    if not os.getenv("GEMINI_API_KEY") and os.getenv("GOOGLE_API_KEY"):
        os.environ["GEMINI_API_KEY"] = os.environ["GOOGLE_API_KEY"]

    model_name = os.getenv("MODEL", "").strip()
    if not model_name:
        model_name = DEFAULT_GEMINI_MODEL
    elif model_name.startswith("gemini-") and "/" not in model_name:
        model_name = f"gemini/{model_name}"

    os.environ["MODEL"] = model_name
    return model_name


def is_rate_limit_error(err_str: str) -> bool:
    """Return True if an exception message indicates an API rate limit or quota error."""
    lowered = err_str.lower()
    return any(
        token in lowered
        for token in ("rate limit", "429", "resource_exhausted", "quota")
    )
