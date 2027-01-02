import json
from unittest.mock import patch

from django.db import OperationalError
from django.test import Client, TestCase, override_settings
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


DEV_SERVER = "http://localhost:5173"


@override_settings(
    CORS_ALLOWED_ORIGINS=[DEV_SERVER], CSRF_TRUSTED_ORIGINS=[DEV_SERVER]
)
class CsrfCorsTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def get_token(self):
        response = self.client.get(reverse("csrf"))
        return response.cookies["csrftoken"].value

    def login(self, **headers):
        return self.client.post(
            reverse("login"),
            data=json.dumps({"email": "a@example.com", "password": "x"}),
            content_type="application/json",
            **headers,
        )

    def test_csrf_endpoint_sets_the_cookie(self):
        response = self.client.get(reverse("csrf"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("csrftoken", response.cookies)

    def test_post_without_token_returns_403(self):
        self.assertEqual(self.login().status_code, 403)

    def test_post_with_token_passes_csrf(self):
        token = self.get_token()
        self.assertEqual(self.login(HTTP_X_CSRFTOKEN=token).status_code, 401)

    def test_post_from_dev_server_passes_csrf(self):
        token = self.get_token()
        response = self.login(HTTP_X_CSRFTOKEN=token, HTTP_ORIGIN=DEV_SERVER)
        self.assertEqual(response.status_code, 401)

    def test_post_from_other_origin_returns_403(self):
        token = self.get_token()
        response = self.login(
            HTTP_X_CSRFTOKEN=token, HTTP_ORIGIN="http://evil.example"
        )
        self.assertEqual(response.status_code, 403)

    def test_cors_allows_dev_server(self):
        response = self.client.get(
            reverse("health-check"), HTTP_ORIGIN=DEV_SERVER
        )
        self.assertEqual(response["Access-Control-Allow-Origin"], DEV_SERVER)
        self.assertEqual(response["Access-Control-Allow-Credentials"], "true")

    def test_cors_blocks_other_origins(self):
        response = self.client.get(
            reverse("health-check"), HTTP_ORIGIN="http://evil.example"
        )
        self.assertNotIn("Access-Control-Allow-Origin", response)
