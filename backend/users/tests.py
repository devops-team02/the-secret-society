from unittest.mock import patch

from django.db import OperationalError
from django.test import TestCase
from django.urls import reverse


class HealthCheckTests(TestCase):
    def test_health_endpoint_returns_ok(self):
        response = self.client.get(reverse("health-check"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok"})

    def test_health_db_endpoint_returns_ok(self):
        response = self.client.get(reverse("health-db"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "ok", "database": "ok"})

    @patch(
        "config.urls.connection.cursor", side_effect=OperationalError("DB down")
    )
    def test_health_db_endpoint_returns_503_on_failure(self, mock_cursor):
        response = self.client.get(reverse("health-db"))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.json(), {"status": "down", "database": "unreachable"}
        )
