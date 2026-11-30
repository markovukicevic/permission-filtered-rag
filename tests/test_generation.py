import json
from types import SimpleNamespace

import pytest

from app.generation import AnswerGenerationError, OpenAIResponsesGenerator
from app.search import Passage


class FakeResponses:
    def __init__(self, payload, status="completed"):
        self.payload = payload
        self.status = status
        self.request = None

    def create(self, **kwargs):
        self.request = kwargs
        output_text = json.dumps(self.payload) if self.payload is not None else ""
        return SimpleNamespace(status=self.status, output_text=output_text)


class FakeClient:
    def __init__(self, payload, status="completed"):
        self.responses = FakeResponses(payload, status)


def test_openai_generator_uses_only_supplied_passages_and_disables_response_storage():
    client = FakeClient(
        {
            "answer": "The payment term is 45 days.",
            "citation_document_ids": ["A-002"],
            "abstained": False,
        }
    )
    generator = OpenAIResponsesGenerator("configured-model", client=client)

    answer = generator.generate(
        "What is the payment term?",
        [Passage("A-002", "Payment is due in 45 days.")],
    )

    assert answer.answer == "The payment term is 45 days."
    assert answer.citation_document_ids == ("A-002",)
    request = client.responses.request
    assert request["model"] == "configured-model"
    assert request["store"] is False
    assert "A-002" in request["input"]
    assert "B-001" not in request["input"]
    citation_items = request["text"]["format"]["schema"]["properties"]["citation_document_ids"]["items"]
    assert citation_items["enum"] == ["A-002"]


def test_openai_generator_rejects_a_citation_outside_retrieved_passages():
    client = FakeClient(
        {
            "answer": "The other tenant pays 60 days.",
            "citation_document_ids": ["B-001"],
            "abstained": False,
        }
    )
    generator = OpenAIResponsesGenerator("configured-model", client=client)

    with pytest.raises(AnswerGenerationError, match="not retrieved"):
        generator.generate("payment term?", [Passage("A-002", "Payment is due in 45 days.")])


def test_openai_generator_requires_citations_for_a_supported_answer():
    client = FakeClient({"answer": "The term is 45 days.", "citation_document_ids": [], "abstained": False})
    generator = OpenAIResponsesGenerator("configured-model", client=client)

    with pytest.raises(AnswerGenerationError, match="must cite"):
        generator.generate("payment term?", [Passage("A-002", "Payment is due in 45 days.")])


def test_openai_generator_accepts_an_abstention_without_citations():
    client = FakeClient({"answer": "The passages do not say.", "citation_document_ids": [], "abstained": True})
    generator = OpenAIResponsesGenerator("configured-model", client=client)

    answer = generator.generate("delivery terms?", [Passage("A-002", "Payment is due in 45 days.")])

    assert answer.answer == "The passages do not say."
    assert answer.citation_document_ids == ()


def test_openai_generator_rejects_incomplete_responses():
    client = FakeClient(None, status="incomplete")
    generator = OpenAIResponsesGenerator("configured-model", client=client)

    with pytest.raises(AnswerGenerationError, match="did not complete"):
        generator.generate("payment term?", [Passage("A-002", "Payment is due in 45 days.")])
