"""Offline browser API checks with generated data only."""

import unittest
from unittest.mock import patch
from studio import app


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.headers = {"X-Distort": "1"}

    def test_rejects_invalid_and_cross_site_requests(self):
        self.assertEqual(
            self.client.get("/", headers={"Host": "example.org"}).status_code, 403
        )
        self.assertEqual(self.client.post("/analyze").status_code, 403)
        response = self.client.post("/analyze", data=b"broken", headers=self.headers)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json)

    def test_public_examples_and_default_mode(self):
        self.assertEqual(self.client.get("/sample/3").status_code, 404)
        sample = self.client.get("/sample/0").data
        self.assertTrue(sample.startswith(b"\x89PNG"))
        fake = {"size": [520, 880], "boxes": [], "sha256": "fixture"}
        with patch("studio.engine"), patch("studio.extract", return_value=fake):
            response = self.client.post("/analyze", data=sample, headers=self.headers)
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            self.assertIsNone(response.json["overlay"])
            report = response.json["report"]
            self.assertEqual(report["configuration"], "B")
            self.assertEqual(report["status"], "review")
            self.assertIsNone(report["lie_factor"]["value"])
            denied = self.client.post(
                "/analyze?confirm=yes", data=sample, headers=self.headers
            )
            self.assertEqual(denied.status_code, 409)
