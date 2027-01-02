import json
from unittest.mock import patch

from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import OperationalError
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import EmailVerification, User
from .views import MailerError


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


class RegistrationTests(TestCase):
    data = {
        "email": "Ann@example.com",
        "display_name": "Ann",
        "password": "Secret-pass-482!",
    }

    @patch("users.views.send_registration_email")
    def test_confirmation_link_verifies_email_only_once(self, send):
        response = self.client.post(
            reverse("register"), self.data, "application/json"
        )
        self.assertEqual(response.status_code, 201)
        user = User.objects.get(email="ann@example.com")
        self.assertFalse(user.is_email_verified)
        token = EmailVerification.objects.get(user=user).token
        send.assert_called_once()
        self.assertTrue(
            send.call_args.args[2].endswith(f"/api/auth/verify/?token={token}")
        )

        url = reverse("verify-email")
        response = self.client.get(url, {"token": token})
        self.assertRedirects(response, "/", fetch_redirect_response=False)
        user.refresh_from_db()
        self.assertTrue(user.is_email_verified)
        self.assertEqual(
            self.client.get(url, {"token": token}).status_code, 400
        )

    @patch("users.views.send_registration_email", side_effect=MailerError)
    def test_mailer_failure_rolls_back_registration(self, send):
        response = self.client.post(
            reverse("register"), self.data, "application/json"
        )
        self.assertEqual(response.status_code, 502)
        self.assertFalse(User.objects.exists())
        self.assertFalse(EmailVerification.objects.exists())


class AccountTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            username="ann@example.com",
            email="ann@example.com",
            display_name="Ann",
            password="test-password",
            is_email_verified=True,
        )

    def login(self, password):
        return self.client.post(
            reverse("login"),
            {"email": self.user.email, "password": password},
            "application/json",
        )

    def test_login_and_logout(self):
        self.assertEqual(self.login("test-password").status_code, 200)
        self.assertEqual(
            self.client.get(reverse("me")).json()["email"], self.user.email
        )
        self.assertEqual(self.client.post(reverse("logout")).status_code, 200)
        self.assertEqual(self.client.get(reverse("me")).status_code, 401)

    def test_wrong_password(self):
        self.assertEqual(self.login("wrong").status_code, 401)

    def test_unverified_email(self):
        self.user.is_email_verified = False
        self.user.save()
        self.assertEqual(self.login("test-password").status_code, 403)

    def test_update_profile(self):
        self.client.force_login(self.user)
        response = self.client.patch(
            reverse("update-profile"),
            {"display_name": " Anna ", "wants_announcements": False},
            "application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.display_name, "Anna")
        self.assertFalse(self.user.wants_announcements)

    def test_invalid_profile_changes(self):
        self.client.force_login(self.user)
        for data in [{"display_name": "  "}, {"wants_announcements": "no"}, {}]:
            with self.subTest(data=data):
                response = self.client.patch(
                    reverse("update-profile"), data, "application/json"
                )
                self.assertEqual(response.status_code, 400)

    @patch("users.views.get_s3_client")
    def test_upload_and_remove_avatar(self, get_s3):
        self.client.force_login(self.user)
        url = reverse("upload-avatar")
        photo = SimpleUploadedFile(
            "ann.png", b"photo", content_type="image/png"
        )
        response = self.client.post(url, {"avatar": photo})
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        key = self.user.avatar_key
        self.assertTrue(key.endswith(".png"))
        self.assertTrue(response.json()["avatar_url"].endswith(key))
        get_s3.return_value.upload_fileobj.assert_called_once()

        response = self.client.delete(url)
        self.assertIsNone(response.json()["avatar_url"])
        self.assertEqual(
            get_s3.return_value.delete_object.call_args.kwargs["Key"], key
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
