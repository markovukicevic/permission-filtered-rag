"""Run the permission-filtered contract demo API."""

from __future__ import annotations

import argparse

import uvicorn

from app.configuration import ConfigurationError, build_answer_generator
from app.service import QueryService
from app.api import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local permission-filtered RAG demo API.")
    parser.add_argument("--port", type=int, default=8000, help="local port (default: 8000)")
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="bind address (default: 127.0.0.1; use 0.0.0.0 inside a container)",
    )
    parser.add_argument(
        "--answer-mode",
        choices=("extractive", "openai"),
        default="extractive",
        help="local extractive answers or optional OpenAI generation",
    )
    parser.add_argument("--model", help="OpenAI model ID; required in OpenAI mode unless set in .env")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    try:
        generator = build_answer_generator(args.answer_mode, args.model)
    except ConfigurationError as exc:
        parser.error(str(exc))

    api = create_app(QueryService(answer_generator=generator))
    uvicorn.run(api, host=args.host, port=args.port, workers=1)


if __name__ == "__main__":
    main()
