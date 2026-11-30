from app.search import Passage, search_passages


def test_search_normalizes_diacritics_in_english_words():
    hits = search_passages("resume update", [Passage("DOC-1", "résumé update details")])

    assert [hit.document_id for hit in hits] == ["DOC-1"]


def test_search_normalizes_grouped_numbers():
    hits = search_passages("orders over 10000", [Passage("DOC-1", "Orders over €10,000 are eligible.")])

    assert [hit.document_id for hit in hits] == ["DOC-1"]
