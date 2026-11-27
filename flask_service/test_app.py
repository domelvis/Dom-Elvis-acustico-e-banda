import unittest
from unittest.mock import patch

from app import app


class FlaskApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.token = patch("app.TOKEN", "test-token")
        self.token.start()
        self.addCleanup(self.token.stop)

    def test_health_is_public(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_internal_lead_endpoint_requires_token(self):
        response = self.client.post(
            "/internal/lead-notification",
            json={
                "lead_id": 1,
                "name": "Cliente",
                "event_type": "Corporativo",
                "city_state": "São Paulo / SP",
            },
        )

        self.assertEqual(response.status_code, 401)

    def test_internal_lead_endpoint_accepts_valid_payload(self):
        response = self.client.post(
            "/internal/lead-notification",
            headers={"X-Internal-Token": "test-token"},
            json={
                "lead_id": 1,
                "name": "Cliente",
                "event_type": "Corporativo",
                "city_state": "São Paulo / SP",
            },
        )

        self.assertEqual(response.status_code, 202)
        self.assertTrue(response.get_json()["accepted"])

    def test_quote_summary_requires_client_and_event(self):
        response = self.client.post(
            "/internal/quote-summary",
            headers={"X-Internal-Token": "test-token"},
            json={"client_name": "Cliente"},
        )

        self.assertEqual(response.status_code, 400)

    def test_quote_summary_formats_optional_details(self):
        response = self.client.post(
            "/internal/quote-summary",
            headers={"X-Internal-Token": "test-token"},
            json={
                "client_name": "Cliente",
                "event_name": "Festa",
                "location": "São Paulo",
                "audience_estimate": 120,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("Solicitante: Cliente", response.get_json()["summary"])
        self.assertIn("Público estimado: 120", response.get_json()["summary"])


if __name__ == "__main__":
    unittest.main()
