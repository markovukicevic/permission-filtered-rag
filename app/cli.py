"""Run a one-shot query against the synthetic local contract fixtures."""

from __future__ import annotations

import argparse
import json

from app.configuration import ConfigurationError, build_answer_generator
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
    if not args.question.strip():
        parser.error("--question must not be blank")

    repository = FixtureRepository()
    try:
        identity = repository.get_identity(args.user)
    except KeyError:
        parser.error(f"Unknown demo user: {args.user}")
    try:
        generator = build_answer_generator(args.answer_mode, args.model)
    except ConfigurationError as exc:
        parser.error(str(exc))
    response = QueryService(repository, generator).ask(identity, args.question)
    print(json.dumps(response.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
