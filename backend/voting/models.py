import uuid

from django.db import models


class Voting(models.Model):
    class VotingType(models.TextChoices):
        PROMOTION = "PROMOTION", "Promotion"
        EXPLORER = "EXPLORER", "Explorer Role"
        EXPULSION = "EXPULSION", "Inquisition Expulsion"

    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        PASSED = "PASSED", "Passed"
        FAILED = "FAILED", "Failed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voting_type = models.CharField(max_length=20, choices=VotingType.choices)
    target_user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="votings_against"
    )
    created_by = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="created_votings"
    )
    reason = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    ends_at = models.DateTimeField()

    class Meta:
        db_table = "votings"

    def __str__(self):
        return f"{self.get_voting_type_display()} vote {self.pk}"


class Vote(models.Model):
    class Choice(models.TextChoices):
        FOR = "FOR", "For"
        AGAINST = "AGAINST", "Against"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    voting = models.ForeignKey(
        Voting, on_delete=models.CASCADE, related_name="votes"
    )
    voter = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="cast_votes"
    )
    choice = models.CharField(max_length=10, choices=Choice.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "votes"
        unique_together = ("voting", "voter")

    def __str__(self):
        return f"Vote {self.pk}"


class ArchitectsHall(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    related_voting = models.ForeignKey(
        Voting, on_delete=models.SET_NULL, null=True, blank=True
    )
    metadata = models.JSONField(default=dict, blank=True)
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "architects_hall"

    def __str__(self):
        return self.title
