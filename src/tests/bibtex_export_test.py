import pytest

from app import app
from entities.reference import Reference


@pytest.fixture
def client(monkeypatch):
    references = [
        Reference(1, "book-key", "book", "Book Author", "A Book", 2024, "Press"),
        Reference(2, "article-key", "article", "Article Author", "An Article", 2023, "Journal"),
    ]
    monkeypatch.setattr("app.get_references", lambda: references)
    monkeypatch.setattr("app.get_tags", lambda: [])
    app.config["TESTING"] = True
    return app.test_client()


def test_index_selects_all_references_and_shows_bibtex_preview(client):
    response = client.get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert html.count('name="reference_ids"') == 2
    assert 'value="1"' in html
    assert 'value="2"' in html
    assert html.count("checked") == 2
    assert "2 of 2 selected" in html
    assert "@book{book-key," in html
    assert "@article{article-key," in html
    assert 'href="/export/bibtex"' not in html


def test_selection_controls_and_responsive_preview_are_present(client):
    html = client.get("/").get_data(as_text=True)

    assert 'id="select-all-references"' in html
    assert 'id="clear-all-references"' in html
    assert 'id="reference-pagination"' in html
    assert 'id="next-reference-page"' in html
    assert 'class="bibtex-preview-panel"' in html
    assert 'aria-labelledby="bibtex-preview-heading"' in html
    assert 'id="bibtex-preview" aria-labelledby="bibtex-preview-heading" tabindex="0"' in html
    assert 'id="selection-count" role="status" aria-live="polite" aria-atomic="true"' in html
    assert "No references are selected." in html


def test_reference_selection_names_identify_the_reference(client):
    html = client.get("/").get_data(as_text=True)

    assert 'aria-label="Include book-key: A Book (2024) in BibTeX export"' in html
    assert 'aria-label="Include article-key: An Article (2023) in BibTeX export"' in html


def test_reference_pagination_is_hidden_until_javascript_checks_page_count(client):
    html = client.get("/").get_data(as_text=True)

    assert 'id="reference-pagination"' in html
    assert (
        'id="reference-pagination" class="reference-pagination" '
        'aria-label="Reference list pages" hidden'
    ) in html


def test_all_references_are_rendered_for_pagination_and_preview(client, monkeypatch):
    references = [
        Reference(index, f"key-{index}", "book", "Author", f"Title {index}", 2024, None)
        for index in range(1, 8)
    ]
    monkeypatch.setattr("app.get_references", lambda: references)

    response = client.get("/")
    html = response.get_data(as_text=True)

    assert html.count('name="reference_ids"') == 7
    assert html.count("checked") == 7
    assert "7 of 7 selected" in html
    assert "@book{key-7," in html


def test_preview_contains_only_selected_references(client):
    response = client.post("/preview/bibtex", json={"reference_ids": [2]})

    assert response.status_code == 200
    assert response.json["count"] == 1
    assert response.json["bibtex"].startswith("@article{article-key,")
    assert "book-key" not in response.json["bibtex"]


def test_preview_supports_empty_selection(client):
    response = client.post("/preview/bibtex", json={"reference_ids": []})

    assert response.status_code == 200
    assert response.json == {"bibtex": "", "count": 0}


def test_download_contains_exactly_selected_references(client):
    response = client.post("/export/bibtex", data={"reference_ids": ["2"]})
    bibtex = response.get_data(as_text=True)

    assert response.status_code == 200
    assert response.mimetype == "application/x-bibtex"
    assert "@article{article-key," in bibtex
    assert "book-key" not in bibtex


def test_download_matches_preview_for_selected_reference_order(client):
    preview = client.post(
        "/preview/bibtex",
        json={"reference_ids": [2, 1]},
    ).json["bibtex"]
    download = client.post(
        "/export/bibtex",
        data={"reference_ids": ["2", "1"]},
    ).get_data(as_text=True)

    assert download == preview


def test_download_supports_empty_selection(client):
    response = client.post("/export/bibtex", data={})

    assert response.status_code == 200
    assert response.get_data(as_text=True) == ""


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"reference_ids": "1"},
        {"reference_ids": [True]},
        {"reference_ids": ["not-an-id"]},
        {"reference_ids": [0]},
        {"reference_ids": [999]},
    ],
)
def test_preview_rejects_invalid_reference_selections(client, payload):
    response = client.post("/preview/bibtex", json=payload)

    assert response.status_code == 400
    assert response.json["error"]


def test_download_rejects_unknown_reference_ids(client):
    response = client.post("/export/bibtex", data={"reference_ids": ["999"]})

    assert response.status_code == 400
