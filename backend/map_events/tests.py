import json

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import MapEntry, MapEntryParticipant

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

        # Join
        join_res = self.client.post(join_url)
        self.assertEqual(join_res.status_code, 201)
        self.assertEqual(join_res.json()["participant_count"], 1)
        self.assertEqual(MapEntryParticipant.objects.count(), 1)

        # Duplicate join -> 409
        dup_res = self.client.post(join_url)
        self.assertEqual(dup_res.status_code, 409)

        # Leave
        leave_res = self.client.delete(leave_url)
        self.assertEqual(leave_res.status_code, 200)
        self.assertEqual(leave_res.json()["participant_count"], 0)
        self.assertEqual(MapEntryParticipant.objects.count(), 0)

        # Leave again -> 404
        missing_res = self.client.delete(leave_url)
        self.assertEqual(missing_res.status_code, 404)
