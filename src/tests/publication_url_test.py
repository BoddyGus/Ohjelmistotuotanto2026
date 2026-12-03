import unittest
from unittest.mock import Mock, patch

from services.publication_url import (
    validate_publication_url,
    fetch_publication_page,
    parse_publication_metadata,
    retrieve_publication_metadata,
    UnsupportedPublicationUrl,
    PublicationMetadataNotFound,
    PublicationFetchError,
)


class TestPublicationUrl(unittest.TestCase):

    def test_https_url_is_accepted(self):

        with patch(
            "services.publication_url._check_public_host"
        ):

            result = validate_publication_url(
                "https://publisher.example/article"
            )

        self.assertEqual(
            result,
            "https://publisher.example/article"
        )

    def test_http_url_is_accepted(self):

        with patch(
            "services.publication_url._check_public_host"
        ):

            result = validate_publication_url(
                "http://publisher.example/article"
            )

        self.assertEqual(
            result,
            "http://publisher.example/article"
        )

    def test_unsupported_protocol_is_rejected(self):

        with self.assertRaises(UnsupportedPublicationUrl):

            validate_publication_url(
                "ftp://publisher.example/article"
            )

    def test_localhost_is_rejected(self):

        with self.assertRaises(UnsupportedPublicationUrl):

            validate_publication_url(
                "http://localhost/article"
            )

    def test_private_ip_is_rejected(self):

        with self.assertRaises(UnsupportedPublicationUrl):

            validate_publication_url(
                "http://127.0.0.1/article"
            )

    def test_url_with_credentials_is_rejected(self):

        with self.assertRaises(UnsupportedPublicationUrl):

            validate_publication_url(
                "https://user:password@publisher.example/article"
            )

    def test_highwire_metadata_is_parsed(self):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Research Article">

                <meta name="citation_author"
                      content="John Smith">

                <meta name="citation_author"
                      content="Jane Doe">

                <meta name="citation_publication_date"
                      content="2024/05/01">

                <meta name="citation_journal_title"
                      content="Journal of Example Research">

                <meta name="citation_type"
                      content="Journal Article">
            </head>
        </html>
        """

        metadata = parse_publication_metadata(html)

        self.assertEqual(
            metadata["title"],
            "Example Research Article"
        )

        self.assertEqual(
            metadata["author"],
            "John Smith and Jane Doe"
        )

        self.assertEqual(
            metadata["year"],
            "2024"
        )

        self.assertEqual(
            metadata["publication"],
            "Journal of Example Research"
        )

        self.assertEqual(
            metadata["type"],
            "article"
        )

        self.assertEqual(
            metadata["citation_key"],
            "Smith2024ExampleResearch"
        )

    def test_conference_metadata_is_parsed(self):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Conference Research Example">

                <meta name="citation_author"
                      content="Jane Doe">

                <meta name="citation_date"
                      content="2023-10-12">

                <meta name="citation_conference_title"
                      content="Example Computing Conference">
            </head>
        </html>
        """

        metadata = parse_publication_metadata(html)

        self.assertEqual(
            metadata["type"],
            "inproceedings"
        )

        self.assertEqual(
            metadata["publication"],
            "Example Computing Conference"
        )

        self.assertEqual(
            metadata["year"],
            "2023"
        )

    def test_book_type_is_recognized(self):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Book">

                <meta name="citation_author"
                      content="John Smith">

                <meta name="citation_publication_date"
                      content="2020">

                <meta name="citation_publisher"
                      content="Example Publisher">

                <meta name="citation_type"
                      content="Book">
            </head>
        </html>
        """

        metadata = parse_publication_metadata(html)

        self.assertEqual(
            metadata["type"],
            "book"
        )

        self.assertEqual(
            metadata["publication"],
            "Example Publisher"
        )

    def test_partial_metadata_is_returned(self):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Research Article">
            </head>
        </html>
        """

        metadata = parse_publication_metadata(html)

        self.assertEqual(
            metadata["title"],
            "Example Research Article"
        )

        self.assertEqual(
            metadata["author"],
            ""
        )

        self.assertEqual(
            metadata["year"],
            ""
        )

    def test_missing_metadata_raises_error(self):

        html = """
        <html>
            <body>
                This page contains no supported bibliographic metadata.
            </body>
        </html>
        """

        with self.assertRaises(PublicationMetadataNotFound):

            parse_publication_metadata(html)

    def test_unknown_reference_type_is_left_empty(self):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Research">

                <meta name="citation_author"
                      content="John Smith">

                <meta name="citation_publication_date"
                      content="2024">

                <meta name="citation_type"
                      content="Unknown Type">
            </head>
        </html>
        """

        metadata = parse_publication_metadata(html)

        self.assertEqual(
            metadata["type"],
            ""
        )

    @patch("services.publication_url.requests.get")
    @patch("services.publication_url.validate_publication_url")
    def test_publication_page_is_downloaded(
        self,
        mock_validate,
        mock_get,
    ):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Research">
            </head>
        </html>
        """

        mock_validate.return_value = (
            "https://publisher.example/article"
        )

        response = Mock()

        response.status_code = 200

        response.headers = {
            "Content-Type": "text/html; charset=utf-8",
            "Content-Length": str(len(html.encode("utf-8"))),
        }

        response.encoding = "utf-8"

        response.iter_content.return_value = [
            html.encode("utf-8")
        ]

        mock_get.return_value = response

        result = fetch_publication_page(
            "https://publisher.example/article"
        )

        self.assertIn(
            "Example Research",
            result
        )

        mock_get.assert_called_once()

        self.assertFalse(
            mock_get.call_args.kwargs["allow_redirects"]
        )

        response.close.assert_called_once()

    @patch("services.publication_url.fetch_publication_page")
    @patch("services.publication_url.validate_publication_url")
    def test_full_metadata_retrieval(
        self,
        mock_validate,
        mock_fetch,
    ):

        html = """
        <html>
            <head>
                <meta name="citation_title"
                      content="Example Research">

                <meta name="citation_author"
                      content="John Smith">

                <meta name="citation_publication_date"
                      content="2024">

                <meta name="citation_journal_title"
                      content="Example Journal">
            </head>
        </html>
        """

        mock_validate.return_value = (
            "https://publisher.example/article"
        )

        mock_fetch.return_value = html

        metadata = retrieve_publication_metadata(
            "https://publisher.example/article"
        )

        self.assertEqual(
            metadata["title"],
            "Example Research"
        )

        self.assertEqual(
            metadata["author"],
            "John Smith"
        )

        self.assertEqual(
            metadata["year"],
            "2024"
        )

        self.assertEqual(
            metadata["type"],
            "article"
        )

        mock_fetch.assert_called_once()


if __name__ == "__main__":
    unittest.main()