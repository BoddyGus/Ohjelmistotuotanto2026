import pytest
import requests

from services.doi_lookup import (
    InvalidDoiError,
    MetadataNotFoundError,
    MetadataProviderError,
    lookup_doi,
    normalize_doi,
)


class FakeResponse:
    def __init__(self, payload=None, status_code=200):
        self.payload = payload
        self.status_code = status_code
        self.ok = status_code < 400

    def json(self):
        return self.payload


def test_normalize_doi_accepts_doi_and_resolver_urls():
    assert normalize_doi(" https://doi.org/10.1038/nphys1170 ") == "10.1038/nphys1170"
    assert normalize_doi("doi:10.1038/nphys1170") == "10.1038/nphys1170"


@pytest.mark.parametrize("doi", ["", "not a DOI", "https://example.com/10.1234/x"])
def test_invalid_doi_is_rejected(doi):
    with pytest.raises(InvalidDoiError):
        lookup_doi(doi)


def test_lookup_maps_crossref_metadata_and_generates_citation_key(monkeypatch):
    payload = {
        "message": {
            "type": "journal-article",
            "title": ["A useful article"],
            "author": [
                {"given": "Ada", "family": "Lovelace"},
                {"name": "Analytical Engine Society"},
            ],
            "published-print": {"date-parts": [[2020, 5, 1]]},
            "container-title": ["Journal of Examples"],
        }
    }
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(payload),
    )

    fields = lookup_doi("https://doi.org/10.1234/example.1")

    assert fields == {
        "doi": "10.1234/example.1",
        "citation_key": "Lovelace2020",
        "type": "article",
        "author": "Lovelace, Ada and Analytical Engine Society",
        "title": "A useful article",
        "year": "2020",
        "publication": "Journal of Examples",
    }


def test_lookup_supports_conference_proceedings(monkeypatch):
    payload = {"message": {"type": "proceedings-article", "title": ["Paper"]}}
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(payload),
    )

    assert lookup_doi("10.1234/paper")["type"] == "inproceedings"


def test_citation_key_uses_only_the_surname_and_year(monkeypatch):
    payload = {
        "message": {
            "type": "journal-article",
            "author": [
                {"given": "José María", "family": "García Márquez"},
                {"given": "Grace", "family": "Hopper"},
            ],
            "issued": {"date-parts": [[2024]]},
        }
    }
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(payload),
    )

    assert lookup_doi("10.1234/example")["citation_key"] == "Garciamarquez2024"


def test_citation_key_is_blank_when_author_or_year_is_unavailable(monkeypatch):
    payload = {"message": {"type": "journal-article", "title": ["No author/year"]}}
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(payload),
    )

    assert lookup_doi("10.1234/example")["citation_key"] == ""


def test_lookup_reports_not_found(monkeypatch):
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(status_code=404),
    )

    with pytest.raises(MetadataNotFoundError, match="No bibliographic information"):
        lookup_doi("10.1234/missing")


def test_lookup_reports_unsupported_type(monkeypatch):
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse({"message": {"type": "dataset"}}),
    )

    with pytest.raises(MetadataNotFoundError, match="not supported"):
        lookup_doi("10.1234/dataset")


def test_lookup_reports_no_usable_metadata(monkeypatch):
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse(
            {"message": {"type": "journal-article", "title": [], "author": []}}
        ),
    )

    with pytest.raises(MetadataNotFoundError, match="No bibliographic metadata"):
        lookup_doi("10.1234/empty")


def test_lookup_reports_provider_failure(monkeypatch):
    def unavailable(url, timeout):
        raise requests.Timeout()

    monkeypatch.setattr("services.doi_lookup.requests.get", unavailable)

    with pytest.raises(MetadataProviderError, match="provider is currently unavailable"):
        lookup_doi("10.1234/example")


def test_lookup_reports_invalid_provider_response(monkeypatch):
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse({"unexpected": {}}),
    )

    with pytest.raises(MetadataProviderError, match="invalid response"):
        lookup_doi("10.1234/example")


def test_lookup_reports_invalid_provider_metadata(monkeypatch):
    monkeypatch.setattr(
        "services.doi_lookup.requests.get",
        lambda url, timeout: FakeResponse({"message": {"type": "journal-article", "author": None}}),
    )

    with pytest.raises(MetadataProviderError, match="invalid metadata"):
        lookup_doi("10.1234/example")
