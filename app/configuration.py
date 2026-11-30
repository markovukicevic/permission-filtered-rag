"""Shared runtime configuration for the CLI and local HTTP server."""

from __future__ import annotations

import os
from pathlib import Path

from app.generation import AnswerGenerationError, AnswerGenerator, OpenAIResponsesGenerator


class ConfigurationError(RuntimeError):
    """Raised when selected runtime settings are missing or invalid."""


def build_answer_generator(answer_mode: str, model: str | None = None) -> AnswerGenerator | None:
    if answer_mode == "extractive":
        return None
    if answer_mode != "openai":
        raise ConfigurationError(f"Unknown answer mode: {answer_mode}")

    try:
        from dotenv import load_dotenv
    except ImportError as exc:
        raise ConfigurationError(
            "OpenAI mode needs optional dependencies; install "
            "`./.venv/bin/python -m pip install -r requirements-openai.txt`."
        ) from exc

    project_env = Path(__file__).resolve().parents[1] / ".env"
    load_dotenv(project_env, override=False)
    configured_model = model or os.environ.get("OPENAI_MODEL")
    if not configured_model:
        raise ConfigurationError("--model or OPENAI_MODEL is required with --answer-mode openai")
    if not os.environ.get("OPENAI_API_KEY"):
        raise ConfigurationError("OPENAI_API_KEY is required with --answer-mode openai")

    try:
        return OpenAIResponsesGenerator(configured_model)
    except (AnswerGenerationError, ValueError) as exc:
        raise ConfigurationError(str(exc)) from exc
