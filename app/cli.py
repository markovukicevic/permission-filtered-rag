"""Run a one-shot query against the synthetic local contract fixtures."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from app.generation import AnswerGenerationError, OpenAIResponsesGenerator
from app.repository import FixtureRepository
from app.service import QueryService


def main() -> None:
    parser = argparse.ArgumentParser(description="Search synthetic contracts using a demo identity.")
    parser.add_argument("--user", required=True, help="fixture user ID, for example a-clerk")
    parser.add_argument("--question", required=True, help="question to search for")
    parser.add_argument(
        "--answer-mode",
        choices=("extractive", "openai"),
        default="extractive",
        help="answer locally from source text or call the OpenAI Responses API",
    )
    parser.add_argument(
        "--model",
        help="OpenAI model ID (or set OPENAI_MODEL in the environment or project .env)",
    )
    args = parser.parse_args()

    repository = FixtureRepository()
    identity = repository.get_identity(args.user)
    generator = None
    if args.answer_mode == "openai":
        try:
            from dotenv import load_dotenv
        except ImportError:
            parser.error(
                "OpenAI mode needs optional dependencies; install "
                "`./.venv/bin/python -m pip install -r requirements-openai.txt`."
            )
        load_dotenv(Path(__file__).resolve().parents[1] / ".env", override=False)
        model = args.model or os.environ.get("OPENAI_MODEL")
        if not model:
            parser.error("--model or OPENAI_MODEL is required with --answer-mode openai")
        if not os.environ.get("OPENAI_API_KEY"):
            parser.error("OPENAI_API_KEY is required with --answer-mode openai")
        try:
            generator = OpenAIResponsesGenerator(model)
        except AnswerGenerationError as exc:
            parser.error(str(exc))
    response = QueryService(repository, generator).ask(identity, args.question)
    print(json.dumps(response.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
