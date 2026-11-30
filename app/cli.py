"""Run a one-shot query against the synthetic local contract fixtures."""

from __future__ import annotations

import argparse
import json

from app.repository import FixtureRepository
from app.service import QueryService


def main() -> None:
    parser = argparse.ArgumentParser(description="Search synthetic contracts using a demo identity.")
    parser.add_argument("--user", required=True, help="fixture user ID, for example a-clerk")
    parser.add_argument("--question", required=True, help="question to search for")
    args = parser.parse_args()

    repository = FixtureRepository()
    identity = repository.get_identity(args.user)
    response = QueryService(repository).ask(identity, args.question)
    print(json.dumps(response.to_dict(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
