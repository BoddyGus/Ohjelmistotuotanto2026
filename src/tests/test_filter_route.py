import pytest

from app import app
from entities.reference import Reference


@pytest.fixture
def client(monkeypatch):
    refs = [
        Reference(1, "smith2020", "article", "John Smith", "zebra title", 2020, "Nature"),
        Reference(2, "smith2021", "article", "John Smith", "Alpha title", 2021, "Science"),
        Reference(3, "jarvinen2020", "book", "Mikko Järvinen", "middle title", 2020, None),
    ]
    monkeypatch.setattr("app.get_references", lambda: refs)
    app.config["TESTING"] = True
    return app.test_client()


def test_index_without_filters_shows_all(client):
    html = client.get("/").get_data(as_text=True)
    assert "smith2020" in html
    assert "smith2021" in html
    assert "jarvinen2020" in html


def test_filter_by_author(client):
    html = client.get("/?author=smith").get_data(as_text=True)
    assert "smith2020" in html
    assert "smith2021" in html
    assert "jarvinen2020" not in html


def test_filter_by_year(client):
    html = client.get("/?year=2021").get_data(as_text=True)
    assert "smith2021" in html
    assert "smith2020" not in html


def test_filter_by_publication(client):
    html = client.get("/?publication=nature").get_data(as_text=True)
    assert "smith2020" in html
    assert "smith2021" not in html


def test_search_is_case_insensitive_and_keeps_search_value(client):
    response = client.get("/?search=SCIENCE")
    html = response.get_data(as_text=True)
    assert "smith2021" in html
    assert "smith2020" not in html
    assert 'name="search" value="SCIENCE"' in html


def test_search_matches_citation_key_title_and_author(client):
    assert "smith2020" in client.get("/?search=SMITH2020").get_data(as_text=True)
    assert "smith2021" in client.get("/?search=ALPHA+TITLE").get_data(as_text=True)
    assert "jarvinen2020" in client.get("/?search=J%C3%84RVINEN").get_data(as_text=True)


def test_search_combines_with_existing_filters(client):
    html = client.get("/?search=smith&year=2021").get_data(as_text=True)
    assert "smith2021" in html
    assert "smith2020" not in html


def test_references_are_sorted_alphabetically_by_title(client):
    html = client.get("/").get_data(as_text=True)
    assert html.index("Alpha title") < html.index("middle title") < html.index("zebra title")


def test_multiple_filters_all_must_match(client):
    html = client.get("/?author=smith&year=2020").get_data(as_text=True)
    assert "smith2020" in html
    assert "smith2021" not in html
    assert "jarvinen2020" not in html


def test_no_matches_shows_message(client):
    html = client.get("/?search=nobody").get_data(as_text=True)
    assert "No references match your search or filters." in html
    assert "No references have been added." not in html


def test_clear_search_and_filters_returns_full_list(client):
    html = client.get("/?search=smith&author=John").get_data(as_text=True)
    assert "jarvinen2020" not in html
    html = client.get("/").get_data(as_text=True)
    assert "jarvinen2020" in html
    assert "No references match" not in html
    assert 'class="button-link" href="/">Clear search and filters</a>' in html