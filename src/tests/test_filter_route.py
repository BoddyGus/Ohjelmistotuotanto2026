import pytest

from app import app
from entities.reference import Reference


@pytest.fixture
def client(monkeypatch):
    refs = [
        Reference(1, "smith2020", "article", "John Smith", "Title A", 2020, "Nature"),
        Reference(2, "smith2021", "article", "John Smith", "Title B", 2021, "Science"),
        Reference(3, "jarvinen2020", "book", "Mikko Järvinen", "Title C", 2020, None),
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


def test_multiple_filters_all_must_match(client):
    html = client.get("/?author=smith&year=2020").get_data(as_text=True)
    assert "smith2020" in html
    assert "smith2021" not in html
    assert "jarvinen2020" not in html


def test_no_matches_shows_message(client):
    html = client.get("/?author=nobody").get_data(as_text=True)
    assert "No references match the selected filters." in html
    assert "No references have been added." not in html


def test_clear_filters_returns_full_list(client):
    client.get("/?author=smith")
    html = client.get("/").get_data(as_text=True)
    assert "jarvinen2020" in html
    assert "No references match" not in html