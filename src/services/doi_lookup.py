import re
import unicodedata
from urllib.parse import quote, unquote

import requests


CROSSREF_API_URL = "https://api.crossref.org/works/{}"
REQUEST_TIMEOUT_SECONDS = 5
DOI_PATTERN = re.compile(r"^10\.\d{4,9}/\S+$", re.IGNORECASE)


class DoiLookupError(Exception):
    """Base error for DOI metadata lookup failures."""


class InvalidDoiError(DoiLookupError):
    """Raised when the submitted value is not a DOI."""


class MetadataNotFoundError(DoiLookupError):
    """Raised when the DOI has no usable metadata in the provider."""


class MetadataProviderError(DoiLookupError):
    """Raised when the metadata provider cannot be reached or understood."""


def normalize_doi(value):
    """Accept a DOI or DOI resolver URL and return the bare DOI string."""
    doi = (value or "").strip()
    doi = re.sub(r"^(?:https?://)?(?:dx\.)?doi\.org/", "", doi, flags=re.IGNORECASE)
    doi = re.sub(r"^doi:\s*", "", doi, flags=re.IGNORECASE)
    doi = unquote(doi)

    if not DOI_PATTERN.fullmatch(doi):
        raise InvalidDoiError("Enter a valid DOI, such as 10.1038/nphys1170.")

    return doi


def _first_value(value):
    if isinstance(value, list):
        return value[0] if value else ""
    return value or ""


def _publication_year(message):
    for date_field in ("published-print", "published-online", "issued"):
        date_parts = message.get(date_field, {}).get("date-parts", [])
        if date_parts and date_parts[0]:
            return str(date_parts[0][0])
    return ""


def _authors(message):
    authors = []
    for author in message.get("author", []):
        if author.get("name"):
            authors.append(author["name"])
            continue
        family = author.get("family", "").strip()
        given = author.get("given", "").strip()
        name = ", ".join(part for part in (family, given) if part)
        if name:
            authors.append(name)
    return " and ".join(authors)


def _citation_key(message, year):
    authors = message.get("author") or []
    if not authors or not year:
        return ""

    first_author = authors[0]
    surname = first_author.get("family", "").strip()
    if not surname:
        name = first_author.get("name", "").strip()
        surname = name.rsplit(" ", 1)[-1] if name else ""

    ascii_surname = unicodedata.normalize("NFKD", surname).encode("ascii", "ignore").decode()
    surname_key = re.sub(r"[^a-zA-Z0-9]", "", ascii_surname).lower()
    formatted_surname = surname_key.capitalize()
    return f"{formatted_surname}{year}" if surname_key else ""


def _reference_type(message):
    crossref_type = message.get("type", "")
    if crossref_type in {"journal-article", "posted-content"}:
        return "article"
    if crossref_type in {"proceedings-article"}:
        return "inproceedings"
    if crossref_type in {"book", "book-chapter", "monograph", "edited-book"}:
        return "book"
    raise MetadataNotFoundError(
        "The DOI was found, but its reference type is not supported."
    )


def _to_reference_fields(message, doi):
    reference_type = _reference_type(message)
    title = _first_value(message.get("title", [])).strip()
    publication = _first_value(message.get("container-title", [])).strip()
    if not publication:
        publication = (message.get("publisher") or "").strip()
    year = _publication_year(message)

    fields = {
        "doi": doi,
        "citation_key": _citation_key(message, year),
        "type": reference_type,
        "author": _authors(message),
        "title": title,
        "year": year,
        "publication": publication,
    }
    if not fields["title"] and not fields["author"] and not fields["year"]:
        raise MetadataNotFoundError("No bibliographic metadata was found for this DOI.")
    return fields


def lookup_doi(value):
    """Retrieve supported reference fields for a DOI from the Crossref API."""
    doi = normalize_doi(value)
    url = CROSSREF_API_URL.format(quote(doi, safe="/()"))

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
    except requests.RequestException as error:
        raise MetadataProviderError(
            "The DOI metadata provider is currently unavailable. Please try again."
        ) from error

    if response.status_code == 404:
        raise MetadataNotFoundError("No bibliographic information was found for that DOI.")
    if not response.ok:
        raise MetadataProviderError(
            "The DOI metadata provider is currently unavailable. Please try again."
        )

    try:
        message = response.json()["message"]
    except (ValueError, KeyError, TypeError) as error:
        raise MetadataProviderError(
            "The DOI metadata provider returned an invalid response. Please try again."
        ) from error

    if not isinstance(message, dict):
        raise MetadataProviderError(
            "The DOI metadata provider returned an invalid response. Please try again."
        )

    try:
        return _to_reference_fields(message, doi)
    except (AttributeError, TypeError) as error:
        raise MetadataProviderError(
            "The DOI metadata provider returned invalid metadata. Please try again."
        ) from error
