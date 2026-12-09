import pytest

import app as app_module
from app import app
from entities.tag import Tag


@pytest.fixture(autouse=True)
def isolate_tag_storage(monkeypatch):
    monkeypatch.setattr(app_module, "get_tags", lambda: [])
    monkeypatch.setattr(
        app_module,
        "set_tags_for_reference",
        lambda reference_id, tag_ids: None,
    )


def test_doi_lookup_prefills_editable_form_without_saving(monkeypatch):
    saved_references = []
    monkeypatch.setattr(app_module, "get_tags", lambda: [Tag(7, "research")])
    metadata = {
        "doi": "10.1234/example",
        "citation_key": "lovelace2020",
        "type": "article",
        "author": "Ada Lovelace",
        "title": "Original title",
        "year": "2020",
        "publication": "Journal",
    }
    monkeypatch.setattr(app_module, "lookup_doi", lambda doi: metadata)
    monkeypatch.setattr(
        app_module,
        "add_reference",
        lambda **reference: saved_references.append(reference),
    )
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post("/lookup_doi", data={"doi": "10.1234/example"})

    assert response.status_code == 200
    assert b"DOI metadata retrieved" in response.data
    assert b'value="lovelace2020"' in response.data
    assert b'value="Ada Lovelace"' in response.data
    assert b'value="Original title"' in response.data
    assert b'name="doi"' in response.data
    assert b'value="7"' in response.data
    assert b"research" in response.data
    assert (
        b'<section class="metadata-lookup" aria-labelledby="doi-lookup-heading">'
        in response.data
    )
    assert not saved_references

    response = client.post(
        "/new_reference",
        data={
            "citation_key": "reviewed-key",
            "type": "article",
            "author": "Edited Author",
            "title": "Edited title",
            "year": "2021",
            "publication": "Edited Journal",
        },
    )

    assert response.status_code == 302
    assert saved_references == [
        {
            "citation_key": "reviewed-key",
            "reference_type": "article",
            "author": "Edited Author",
            "title": "Edited title",
            "year": 2021,
            "publication": "Edited Journal",
        }
    ]


def test_doi_lookup_displays_invalid_doi_error(monkeypatch):
    def invalid_doi(doi):
        raise app_module.DoiLookupError("Enter a valid DOI.")

    monkeypatch.setattr(app_module, "lookup_doi", invalid_doi)
    app.config["TESTING"] = True

    response = app.test_client().post("/lookup_doi", data={"doi": "not-doi"})

    assert response.status_code == 400
    assert b"Enter a valid DOI." in response.data
    assert b'value="not-doi"' in response.data


def test_doi_lookup_displays_provider_error(monkeypatch):
    def unavailable(doi):
        raise app_module.DoiLookupError("The DOI metadata provider is unavailable.")

    monkeypatch.setattr(app_module, "lookup_doi", unavailable)
    app.config["TESTING"] = True

    response = app.test_client().post("/lookup_doi", data={"doi": "10.1234/example"})

    assert response.status_code == 400
    assert b"The DOI metadata provider is unavailable." in response.data
