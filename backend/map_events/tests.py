import json
import uuid
from unittest.mock import patch
from urllib.error import URLError

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import EventAnnouncement, MapEntry, MapEntryParticipant
from .notifications import _post_to_mailer, send_announcement

User = get_user_model()


class MapEventsApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            email="tester@example.com",
            password="StrongPassword123!",
            display_name="Tester",
            password_hash="hashed",
        )
        self.other_user = User.objects.create_user(
            username="joiner",
            email="joiner@example.com",
            password="StrongPassword123!",
            display_name="Joiner",
            password_hash="hashed",
        )
        self.entry = MapEntry.objects.create(
            title="Secret Meetup",
            description="At the old clocktower",
            latitude="49.841900",
            longitude="24.031500",
            created_by=self.user,
        )

    def test_list_events(self):
        response = self.client.get(reverse("map-events"))
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data["events"]), 1)
        self.assertEqual(data["events"][0]["title"], "Secret Meetup")
        self.assertEqual(data["events"][0]["participant_count"], 0)

    def test_create_event_requires_auth(self):
        response = self.client.post(
            reverse("map-events"),
            data=json.dumps(
                {"title": "New", "latitude": 49.8, "longitude": 24.0}
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)

    def test_create_event_authenticated(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("map-events"),
            data=json.dumps(
                {
                    "title": "New Spot",
                    "description": "Hidden cafe",
                    "latitude": 49.85,
                    "longitude": 24.02,
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(MapEntry.objects.count(), 2)
        self.assertEqual(response.json()["title"], "New Spot")

    def test_join_and_leave_event(self):
        self.client.force_login(self.other_user)
        join_url = reverse("map-event-join", kwargs={"entry_id": self.entry.id})
        leave_url = reverse(
            "map-event-leave", kwargs={"entry_id": self.entry.id}
        )

        join_res = self.client.post(join_url)
        self.assertEqual(join_res.status_code, 201)
        self.assertEqual(join_res.json()["participant_count"], 1)
        self.assertEqual(MapEntryParticipant.objects.count(), 1)

        dup_res = self.client.post(join_url)
        self.assertEqual(dup_res.status_code, 409)

        leave_res = self.client.delete(leave_url)
        self.assertEqual(leave_res.status_code, 200)
        self.assertEqual(leave_res.json()["participant_count"], 0)
        self.assertEqual(MapEntryParticipant.objects.count(), 0)

        missing_res = self.client.delete(leave_url)
        self.assertEqual(missing_res.status_code, 404)

    def _detail_url(self, entry_id=None):
        return reverse(
            "map-event-detail", kwargs={"entry_id": entry_id or self.entry.id}
        )

    def _patch(self, data, entry_id=None):
        return self.client.patch(
            self._detail_url(entry_id),
            data=json.dumps(data),
            content_type="application/json",
        )

    def test_get_event_matches_list(self):
        response = self.client.get(self._detail_url())
        self.assertEqual(response.status_code, 200)
        listed = self.client.get(reverse("map-events")).json()["events"][0]
        self.assertEqual(response.json(), listed)

    def test_creator_can_edit_event(self):
        self.client.force_login(self.user)
        response = self._patch({"title": "New title"})
        self.assertEqual(response.status_code, 200)
        self.entry.refresh_from_db()
        self.assertEqual(self.entry.title, "New title")
        self.assertEqual(self.entry.description, "At the old clocktower")

    def test_edit_with_invalid_data_changes_nothing(self):
        self.client.force_login(self.user)
        for data in (
            {"title": ""},
            {"title": "New", "latitude": "abc"},
            {"title": "New", "longitude": 500},
            {"title": "New", "event_date": "tomorrow"},
        ):
            with self.subTest(data=data):
                self.assertEqual(self._patch(data).status_code, 400)
                self.entry.refresh_from_db()
                self.assertEqual(self.entry.title, "Secret Meetup")

    def test_creator_can_delete_event_with_participants(self):
        MapEntryParticipant.objects.create(
            entry=self.entry, user=self.other_user
        )
        self.client.force_login(self.user)
        response = self.client.delete(self._detail_url())
        self.assertEqual(response.status_code, 204)
        self.assertEqual(MapEntry.objects.count(), 0)
        self.assertEqual(MapEntryParticipant.objects.count(), 0)

    def test_edit_and_delete_require_login(self):
        self.assertEqual(self._patch({"title": "X"}).status_code, 401)
        response = self.client.delete(self._detail_url())
        self.assertEqual(response.status_code, 401)
        self.assertEqual(MapEntry.objects.count(), 1)

    def test_other_user_cannot_edit_or_delete(self):
        self.client.force_login(self.other_user)
        self.assertEqual(self._patch({"title": "X"}).status_code, 403)
        response = self.client.delete(self._detail_url())
        self.assertEqual(response.status_code, 403)
        self.assertEqual(MapEntry.objects.count(), 1)

    def test_missing_event_returns_404(self):
        self.client.force_login(self.user)
        missing = uuid.uuid4()
        url = self._detail_url(missing)
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self._patch({"title": "X"}, missing).status_code, 404)
        self.assertEqual(self.client.delete(url).status_code, 404)

    def test_is_joined_field(self):
        url = reverse("map-events")
        MapEntryParticipant.objects.create(
            entry=self.entry, user=self.other_user
        )

        event = self.client.get(url).json()["events"][0]
        self.assertFalse(event["is_joined"])

        self.client.force_login(self.other_user)
        event = self.client.get(url).json()["events"][0]
        self.assertTrue(event["is_joined"])

        self.client.force_login(self.user)
        event = self.client.get(url).json()["events"][0]
        self.assertFalse(event["is_joined"])

    def test_participants_list(self):
        url = reverse(
            "get_list_participant_map_event", kwargs={"entry_id": self.entry.id}
        )

        self.assertEqual(self.client.get(url).status_code, 401)

        self.client.force_login(self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["participants"], [])

        MapEntryParticipant.objects.create(
            entry=self.entry, user=self.other_user
        )
        participants = self.client.get(url).json()["participants"]
        self.assertEqual(len(participants), 1)
        self.assertEqual(participants[0]["display_name"], "Joiner")
        self.assertNotIn("email", participants[0])

        missing = reverse(
            "get_list_participant_map_event", kwargs={"entry_id": uuid.uuid4()}
        )
        self.assertEqual(self.client.get(missing).status_code, 404)

    def test_event_detail_keeps_is_joined(self):
        MapEntryParticipant.objects.create(entry=self.entry, user=self.user)
        self.assertFalse(
            self.client.get(self._detail_url()).json()["is_joined"]
        )

        self.client.force_login(self.user)
        self.assertTrue(self.client.get(self._detail_url()).json()["is_joined"])
        self.assertTrue(self._patch({"title": "New"}).json()["is_joined"])


class EventAnnouncementTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(
            username="creator@example.com",
            email="creator@example.com",
            password="StrongPassword123!",
            display_name="Creator",
            is_email_verified=True,
        )
        self.subscriber = User.objects.create_user(
            username="sub@example.com",
            email="sub@example.com",
            password="StrongPassword123!",
            display_name="Subscriber",
            is_email_verified=True,
        )
        self.opted_out = User.objects.create_user(
            username="quiet@example.com",
            email="quiet@example.com",
            password="StrongPassword123!",
            display_name="Quiet",
            is_email_verified=True,
            wants_announcements=False,
        )
        self.entry = MapEntry.objects.create(
            title="Meetup",
            latitude="50.450000",
            longitude="30.520000",
            created_by=self.creator,
        )
        for user in (self.subscriber, self.opted_out):
            MapEntryParticipant.objects.create(entry=self.entry, user=user)
        self.client.force_login(self.creator)

    def sent_emails(self, mock_send):
        return sorted(mock_send.call_args.args[0])

    @patch("map_events.notifications.send_announcement", return_value=None)
    def test_new_event_emails_subscribers(self, mock_send):
        response = self.client.post(
            reverse("map-events"),
            data=json.dumps(
                {"title": "New", "latitude": 50.4, "longitude": 30.5}
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(self.sent_emails(mock_send), ["sub@example.com"])

    @patch("map_events.notifications.send_announcement", return_value=None)
    def test_changed_event_emails_participants(self, mock_send):
        response = self.client.patch(
            f"/api/map/events/{self.entry.id}/",
            data=json.dumps({"title": "Moved"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.sent_emails(mock_send), ["sub@example.com"])

    @patch("map_events.notifications.send_announcement", return_value=None)
    def test_cancelled_event_emails_participants(self, mock_send):
        response = self.client.delete(f"/api/map/events/{self.entry.id}/")
        self.assertEqual(response.status_code, 204)
        self.assertEqual(self.sent_emails(mock_send), ["sub@example.com"])

    @patch("map_events.notifications.threading.Thread")
    def test_email_is_sent_in_background_after_commit(self, mock_thread):
        with self.captureOnCommitCallbacks(execute=True):
            send_announcement(["a@example.com"], "Hi", "Text")
        mock_thread.assert_called_once()
        self.assertTrue(mock_thread.call_args.kwargs["daemon"])
        mock_thread.return_value.start.assert_called_once()


class AnnouncementStatusTests(TestCase):
    def setUp(self):
        self.creator = User.objects.create_user(
            username="creator@example.com",
            email="creator@example.com",
            password="StrongPassword123!",
            display_name="Creator",
        )
        self.other = User.objects.create_user(
            username="other@example.com",
            email="other@example.com",
            password="StrongPassword123!",
            display_name="Other",
        )
        self.entry = MapEntry.objects.create(
            title="Meetup",
            latitude="50.450000",
            longitude="30.520000",
            created_by=self.creator,
        )
        self.announcement = EventAnnouncement.objects.create(
            entry=self.entry, subject="New event: Meetup"
        )
        self.detail_url = f"/api/map/events/{self.entry.id}/"

    @patch("map_events.notifications.threading.Thread")
    def test_send_saves_pending_status(self, _):
        announcement = send_announcement(
            ["a@example.com"], "Hi", "Text", entry=self.entry
        )
        self.assertEqual(announcement.status, EventAnnouncement.Status.PENDING)
        self.assertEqual(announcement.entry, self.entry)

    def test_no_emails_saves_nothing(self):
        self.assertIsNone(send_announcement([], "Hi", "Text"))

    @patch.dict("os.environ", {"MAILER_URL": "http://mailer:8080"})
    @patch("map_events.notifications.urllib.request.urlopen")
    def test_success_marks_sent(self, _):
        _post_to_mailer(self.announcement.id, ["a@example.com"], "Hi", "Text")
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.status, EventAnnouncement.Status.SENT
        )

    @patch.dict("os.environ", {"MAILER_URL": "http://mailer:8080"})
    @patch(
        "map_events.notifications.urllib.request.urlopen",
        side_effect=URLError("connection refused"),
    )
    def test_mailer_error_marks_failed(self, _):
        _post_to_mailer(self.announcement.id, ["a@example.com"], "Hi", "Text")
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.status, EventAnnouncement.Status.FAILED
        )
        self.assertIn("connection refused", self.announcement.error)

    @patch.dict("os.environ", {"MAILER_URL": ""})
    def test_missing_mailer_url_marks_failed(self):
        _post_to_mailer(self.announcement.id, ["a@example.com"], "Hi", "Text")
        self.announcement.refresh_from_db()
        self.assertEqual(
            self.announcement.status, EventAnnouncement.Status.FAILED
        )

    def test_creator_sees_status(self):
        self.announcement.status = EventAnnouncement.Status.FAILED
        self.announcement.save()
        self.client.force_login(self.creator)

        detail = self.client.get(self.detail_url).json()
        self.assertEqual(detail["announcement"]["status"], "failed")

        events = self.client.get(reverse("map-events")).json()["events"]
        self.assertEqual(events[0]["announcement"]["status"], "failed")

    def test_others_do_not_see_status(self):
        self.client.force_login(self.other)
        self.assertIsNone(
            self.client.get(self.detail_url).json()["announcement"]
        )
        events = self.client.get(reverse("map-events")).json()["events"]
        self.assertIsNone(events[0]["announcement"])

    def test_cancelled_announcement_is_kept(self):
        self.entry.delete()
        self.announcement.refresh_from_db()
        self.assertIsNone(self.announcement.entry)
