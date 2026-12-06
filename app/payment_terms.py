"""Interpret explicit payment clauses for the synthetic Atlas Supply pilot."""

import re
from decimal import Decimal

from app.generation import GeneratedAnswer
from app.search import Passage

_AMOUNT = r"\d+(?:,\d{3})*(?:\.\d{1,2})?"
_THRESHOLD = re.compile(rf"For orders over €({_AMOUNT}), payment is due in (\d+) days\.", re.I)
_STANDARD = re.compile(r"The standard payment term is (\d+) days\.", re.I)
_GENERAL = re.compile(rf"Payment is due in (\d+) days, including orders over €({_AMOUNT})\.", re.I)
_NO_SPECIAL = "This document does not define special terms for orders over a certain amount."


def _amount(value: str) -> Decimal:
    return Decimal(value.replace(",", ""))


def _answer(text: str, *sources: Passage) -> GeneratedAnswer:
    return GeneratedAnswer(text, tuple(dict.fromkeys(source.document_id for source in sources)))


def interpret_payment_terms(
    question: str, passages: list[Passage], limit: int
) -> GeneratedAnswer | None:
    """Return a pilot answer, or None to use ordinary retrieval."""
    if not re.search(r"\bAtlas Supply\b", question, re.I):
        return None

    if re.search(r"\blate[- ]payment penalt(?:y|ies)\b", question, re.I):
        if any("penalt" in passage.text.casefold() for passage in passages):
            return None
        return _answer("No late-payment penalty was found in the accessible contract text.")

    order = re.search(rf"\border of\s+(?:exactly\s+)?€({_AMOUNT})(?=[?\s]|\.$|$)", question, re.I)
    if not order or not re.search(r"\bpayment terms?\b", question, re.I):
        return None

    amount = _amount(order[1])
    applicable = []
    excluded = []
    standard = []
    for passage in passages:
        if match := _THRESHOLD.fullmatch(passage.text):
            group = applicable if amount > _amount(match[1]) else excluded
            group.append((match[2], passage))
        elif match := _GENERAL.fullmatch(passage.text):
            applicable.append((match[1], passage))
        elif match := _STANDARD.fullmatch(passage.text):
            standard.append((match[1], passage))

    terms = applicable or standard
    if not terms:
        return _answer("No matching passage was found in your accessible contracts.")
    if len({days for days, _ in terms}) > 1:
        sources = [source for _, source in terms]
        return _answer(
            "The accessible clauses give different payment terms. Manual review is needed.",
            *sources[:limit],
        )

    days, source = terms[0]
    if applicable:
        return _answer(f"{days} days. {source.text}", source)
    if excluded and limit >= 2:
        _, threshold = excluded[0]
        return _answer(
            f"{days} days under the standard contract. The order amount does not exceed "
            f"the amendment's threshold. {threshold.text}",
            source, threshold,
        )
    no_special = next(
        (p for p in passages if p.document_id == source.document_id and p.text == _NO_SPECIAL),
        None,
    )
    if no_special:
        return _answer(
            f"The general payment term is {days} days. The accessible standard contract "
            "does not specify a special term for this order amount. "
            "Request manual review if the order-specific term needs confirmation.",
            source,
        )
    return _answer(
        f"The accessible contract lists a general term of {days} days. "
        "The applicable term for this order could not be confirmed.",
        source,
    )
