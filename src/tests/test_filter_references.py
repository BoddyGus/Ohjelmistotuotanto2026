from entities.reference import Reference
from repositories.reference_repository import filter_references


def make_refs():
    return [
        Reference(1, "smith2020", "article", "John Smith", "A", 2020, "Nature"),
        Reference(2, "smith2021", "article", "John Smith", "B", 2021, "Science"),
        Reference(3, "jarvinen2020", "book", "Mikko Järvinen", "C", 2020, None),
    ]


def test_no_filters_returns_all():
    refs = make_refs()
    assert filter_references(refs) == refs


def test_filter_by_author_is_partial_and_case_insensitive():
    refs = make_refs()
    assert filter_references(refs, author="smith") == [refs[0], refs[1]]


def test_filter_by_author_handles_umlauts():
    refs = make_refs()
    assert filter_references(refs, author="JÄRVINEN") == [refs[2]]


def test_filter_by_year():
    refs = make_refs()
    assert filter_references(refs, year=2020) == [refs[0], refs[2]]
    assert filter_references(refs, year="2020") == [refs[0], refs[2]]


def test_filter_by_publication():
    refs = make_refs()
    assert filter_references(refs, publication="nat") == [refs[0]]


def test_search_matches_citation_key_title_author_and_publication_case_insensitively():
    refs = make_refs()
    assert filter_references(refs, search="SMITH2020") == [refs[0]]
    assert filter_references(refs, search="i") == refs
    assert filter_references(refs, search="MIKKO JÄRVINEN") == [refs[2]]
    assert filter_references(refs, search="SCIENCE") == [refs[1]]


def test_multiple_filters_must_all_match():
    refs = make_refs()
    assert filter_references(refs, author="smith", year=2021) == [refs[1]]


def test_search_combines_with_existing_filters():
    refs = make_refs()
    assert filter_references(refs, search="smith", year=2021) == [refs[1]]


def test_results_are_sorted_alphabetically_by_title_without_case_sensitivity():
    refs = [
        Reference(1, "z", "article", "Author", "zebra", 2020, None),
        Reference(2, "a", "article", "Author", "Alpha", 2020, None),
        Reference(3, "m", "article", "Author", "bravo", 2020, None),
    ]
    assert filter_references(refs) == [refs[1], refs[2], refs[0]]


def test_no_matches_returns_empty_list():
    refs = make_refs()
    assert filter_references(refs, author="nobody") == []