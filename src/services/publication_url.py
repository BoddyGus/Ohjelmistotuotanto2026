"""
Retrieve bibliographic metadata from publication webpages.

Supported websites must provide citation_* HTML metadata.
"""


import ipaddress
import re
import socket

from collections import defaultdict
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import requests


REQUEST_TIMEOUT = 10
MAX_REDIRECTS = 5


# Exceptions


class PublicationUrlError(Exception):
    """Base exception for publication URL errors."""


class UnsupportedPublicationUrl(PublicationUrlError):
    """Raised when a URL or website is unsupported."""


class PublicationMetadataNotFound(PublicationUrlError):
    """Raised when bibliographic metadata cannot be found."""


class PublicationFetchError(PublicationUrlError):
    """Raised when a webpage cannot be retrieved."""


# URL validation


def _check_public_host(hostname, port):
    """Reject hostnames that resolve to private IP addresses."""

    try:
        addresses = socket.getaddrinfo(
            hostname,
            port,
            type=socket.SOCK_STREAM,
        )
    except OSError as error:
        raise PublicationFetchError(
            "The publication website could not be reached."
        ) from error

    for address in addresses:
        ip = ipaddress.ip_address(address[4][0].split("%")[0])

        if not ip.is_global:
            raise UnsupportedPublicationUrl(
                "Local and private network addresses are not supported."
            )


def validate_publication_url(url):
    """Validate a publication URL."""

    if not isinstance(url, str) or not url.strip():
        raise UnsupportedPublicationUrl(
            "Please enter a publication URL."
        )

    if len(url) > 2048 or "\\" in url:
        raise UnsupportedPublicationUrl(
            "The publication URL is invalid."
        )

    try:
        parsed = urlsplit(url.strip())
        hostname = parsed.hostname
        port = parsed.port
    except ValueError as error:
        raise UnsupportedPublicationUrl(
            "The publication URL is invalid."
        ) from error

    if parsed.scheme.lower() not in ("http", "https") or not hostname:
        raise UnsupportedPublicationUrl(
            "Only HTTP and HTTPS publication URLs are supported."
        )

    if parsed.username is not None or parsed.password is not None:
        raise UnsupportedPublicationUrl(
            "URLs containing login credentials are not supported."
        )

    if port is not None and port not in (80, 443):
        raise UnsupportedPublicationUrl(
            "Non-standard ports are not supported."
        )

    hostname = hostname.lower().rstrip(".")

    if (
        hostname == "localhost"
        or hostname.endswith(".localhost")
        or hostname.endswith(".local")
        or hostname.endswith(".internal")
    ):
        raise UnsupportedPublicationUrl(
            "Local network addresses are not supported."
        )

    request_port = port or (
        443 if parsed.scheme.lower() == "https" else 80
    )

    try:
        ip = ipaddress.ip_address(hostname)
        if not ip.is_global:
            raise UnsupportedPublicationUrl(
                "Private IP addresses are not supported."
            )
    except ValueError:
        _check_public_host(hostname, request_port)

    return url.strip()


# Fetch publication webpage


# pylint: disable=too-many-branches
def fetch_publication_page(url):
    """Download a publication webpage and handle redirects safely."""

    current_url = url

    for redirect_number in range(MAX_REDIRECTS + 1):

        current_url = validate_publication_url(current_url)

        try:
            response = requests.get(
                current_url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=False,
                stream=True,
                headers={
                    "User-Agent": "PookiReferenceImporter/1.0",
                    "Accept": "text/html",
                },
            )
        except requests.RequestException as error:
            raise PublicationFetchError(
                "The publication webpage could not be retrieved."
            ) from error

        try:
            if response.status_code in (301, 302, 303, 307, 308):

                if redirect_number >= MAX_REDIRECTS:
                    raise PublicationFetchError(
                        "Too many redirects."
                    )

                location = response.headers.get("Location")

                if not location:
                    raise PublicationFetchError(
                        "Invalid redirect."
                    )

                current_url = urljoin(current_url, location)
                continue

            if response.status_code == 404:
                raise PublicationMetadataNotFound(
                    "The publication webpage was not found."
                )

            if response.status_code < 200 or response.status_code >= 300:
                raise PublicationFetchError(
                    "The publication webpage could not be accessed."
                )

            content_type = response.headers.get(
                "Content-Type", ""
            ).split(";")[0].lower().strip()

            if content_type not in (
                "text/html",
                "application/xhtml+xml",
            ):
                raise UnsupportedPublicationUrl(
                    "The website does not provide a supported HTML page."
                )

            content = bytearray()

            for chunk in response.iter_content(chunk_size=8192):

                if not chunk:
                    continue

                content.extend(chunk)

                if len(content) > 2 * 1024 * 1024:
                    raise PublicationFetchError(
                        "The publication webpage is too large."
                    )

            if not content:
                raise PublicationMetadataNotFound(
                    "The publication webpage is empty."
                )

            return bytes(content).decode(
                response.encoding or "utf-8",
                errors="replace",
            )

        finally:
            response.close()

    raise PublicationFetchError(
        "The publication webpage could not be retrieved."
    )


# Read HTML metadata


class PublicationHTMLParser(HTMLParser):
    """Read citation metadata from HTML meta elements."""

    def __init__(self):
        super().__init__()
        self.metadata = defaultdict(list)

    def handle_starttag(self, tag, attrs):

        if tag.lower() != "meta":
            return

        attributes = dict(attrs)

        name = attributes.get("name", "").lower()
        content = attributes.get("content", "")

        if name.startswith("citation_") and content:
            self.metadata[name].append(content.strip())


# pylint: disable=too-many-locals
def parse_publication_metadata(html):
    """Extract bibliographic information from HTML metadata."""

    parser = PublicationHTMLParser()
    parser.feed(html)

    metadata = parser.metadata

    def first_value(field):
        values = metadata.get(field, [])
        return values[0].strip() if values else ""

    title = first_value("citation_title")

    authors = metadata.get("citation_author", [])
    author = " and ".join(
        name.strip() for name in authors if name.strip()
    )

    date = (
        first_value("citation_publication_date")
        or first_value("citation_date")
        or first_value("citation_online_date")
        or first_value("citation_year")
    )

    year_match = re.search(r"\b(?:1[0-9]{3}|2[0-9]{3})\b", date)
    year = year_match.group(0) if year_match else ""

    journal = first_value("citation_journal_title")
    conference = first_value("citation_conference_title")
    publisher = first_value("citation_publisher")

    publication = journal or conference or publisher

    publication_type = first_value("citation_type").lower()

    if "conference" in publication_type or "proceedings" in publication_type:
        reference_type = "inproceedings"
    elif "book" in publication_type:
        reference_type = "book"
    elif "journal" in publication_type or journal:
        reference_type = "article"
    elif conference:
        reference_type = "inproceedings"
    else:
        reference_type = ""

    if not title and not author and not year:
        raise PublicationMetadataNotFound(
            "No supported bibliographic information was found."
        )

    # Suggest a citation key based on the first author's surname.
    first_author = author.split(" and ", maxsplit=1)[0].strip()

    if "," in first_author:
        surname = first_author.split(",")[0]
    else:
        surname = first_author.split()[-1] if first_author else ""

    surname = re.sub(r"[^A-Za-z0-9]", "", surname)

    title_words = re.findall(r"[A-Za-z0-9]+", title)
    title_part = "".join(word.capitalize() for word in title_words[:2])

    citation_key = f"{surname}{year}{title_part}" or "reference"

    return {
        "citation_key": citation_key,
        "type": reference_type,
        "author": author,
        "title": title,
        "year": year,
        "publication": publication,
    }


# Main function


def retrieve_publication_metadata(url):
    """Retrieve publication metadata using a URL."""

    validated_url = validate_publication_url(url)

    html = fetch_publication_page(validated_url)

    return parse_publication_metadata(html)
