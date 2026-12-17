import uuid
from django.db import models


class MapEntry(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    latitude = models.FloatField()
    longitude = models.FloatField()
    created_by = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="created_map_entries"
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    event_date = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "map_entries"


class MapEntryParticipant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    map_entry = models.ForeignKey(
        MapEntry, on_delete=models.CASCADE, related_name="participants"
    )
    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="joined_map_entries"
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "map_entry_participants"
        unique_together = ("map_entry", "user")


class MapApproval(models.Model):
    class Decision(models.TextChoices):
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    map_entry = models.ForeignKey(
        MapEntry, on_delete=models.CASCADE, related_name="approvals"
    )
    reviewed_by = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="map_approvals"
    )
    decision = models.CharField(max_length=20, choices=Decision.choices)
    comment = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "map_approvals"