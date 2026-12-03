# pylint: disable=wrong-import-position
import os
import unittest
from unittest.mock import patch


# Set test configuration before importing the application.
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("SECRET_KEY", "test-secret")

import app as app_module

from services.publication_url import (
    UnsupportedPublicationUrl,
    PublicationMetadataNotFound,
    PublicationFetchError,
)


class TestPublicationUrlRoute(unittest.TestCase):

    def setUp(self):

        app_module.app.config["TESTING"] = True

        self.client = app_module.app.test_client()

    def test_metadata_is_returned_successfully(self):

        metadata = {
            "citation_key": "Smith2024Example",
            "type": "article",
            "author": "John Smith",
            "title": "Example Research Article",
            "year": "2024",
            "publication": "Example Journal",
        }

        with patch.object(
            app_module,
            "retrieve_publication_metadata",
            return_value=metadata,
        ), patch.object(
            app_module,
            "add_reference",
        ) as add_reference_mock:

            response = self.client.post(
                "/fetch_reference_metadata",
                json={
                    "url": "https://publisher.example/article"
                },
            )

        self.assertEqual(response.status_code, 200)

        result = response.get_json()

        self.assertTrue(result["success"])

        self.assertEqual(
            result["metadata"],
            metadata,
        )

        # Retrieving information must not save a reference.
        add_reference_mock.assert_not_called()

    def test_unsupported_url_returns_bad_request(self):

        with patch.object(
            app_module,
            "retrieve_publication_metadata",
            side_effect=UnsupportedPublicationUrl(
                "Only HTTP and HTTPS publication URLs are supported."
            ),
        ):

            response = self.client.post(
                "/fetch_reference_metadata",
                json={
                    "url": "ftp://publisher.example/article"
                },
            )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            response.get_json()["success"]
        )

    def test_missing_metadata_returns_unprocessable_entity(self):

        with patch.object(
            app_module,
            "retrieve_publication_metadata",
            side_effect=PublicationMetadataNotFound(
                "No supported bibliographic information was found."
            ),
        ):

            response = self.client.post(
                "/fetch_reference_metadata",
                json={
                    "url": "https://publisher.example/article"
                },
            )

        self.assertEqual(response.status_code, 422)

        self.assertFalse(
            response.get_json()["success"]
        )

    def test_fetch_error_returns_bad_gateway(self):

        with patch.object(
            app_module,
            "retrieve_publication_metadata",
            side_effect=PublicationFetchError(
                "The publication webpage could not be reached."
            ),
        ):

            response = self.client.post(
                "/fetch_reference_metadata",
                json={
                    "url": "https://publisher.example/article"
                },
            )

        self.assertEqual(response.status_code, 502)

        self.assertFalse(
            response.get_json()["success"]
        )

    def test_missing_url_returns_bad_request(self):

        response = self.client.post(
            "/fetch_reference_metadata",
            json={},
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            response.get_json()["success"]
        )

    def test_invalid_json_returns_bad_request(self):

        response = self.client.post(
            "/fetch_reference_metadata",
            data="invalid json",
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            response.get_json()["success"]
        )

    def test_non_dictionary_json_returns_bad_request(self):

        response = self.client.post(
            "/fetch_reference_metadata",
            json=["unexpected", "data"],
        )

        self.assertEqual(response.status_code, 400)

        self.assertFalse(
            response.get_json()["success"]
        )


if __name__ == "__main__":
    unittest.main()