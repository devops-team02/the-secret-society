import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    is_email_verified = models.BooleanField(default=False)
    password_hash = models.CharField(max_length=128)
    display_name = models.CharField(max_length=50)
    avatar_key = models.CharField(max_length=255, blank=True, default="")

    class Rank(models.TextChoices):
        BRONZE = "BRONZE", "Bronze"
        SILVER = "SILVER", "Silver"
        GOLD = "GOLD", "Gold"
        ARCHITECT = "ARCHITECT", "Architect"

    rank = models.CharField(
        max_length=20,
        choices=Rank.choices,
        default=Rank.BRONZE,
    )

    is_explorer = models.BooleanField(default=False)
    is_inquisitor = models.BooleanField(default=False)
    is_collection_public = models.BooleanField(default=True)
    wants_announcements = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Invite(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=255, unique=True)
    target_email = models.EmailField()
    invited_by = models.ForeignKey("User", on_delete=models.CASCADE)
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = "invites"

    def __str__(self):
        return f"Invite {self.pk}"


class EmailVerification(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey("User", on_delete=models.CASCADE)
    token = models.CharField(max_length=255, unique=True)
    is_verified = models.BooleanField(default=False)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = "email_verifications"

    def __str__(self):
        return f"Email verification {self.pk}"


class DailySecret(models.Model):
    id = models.AutoField(primary_key=True)
    gatekeeper_password = models.CharField(max_length=255)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()

    class Meta:
        db_table = "daily_secrets"

    def __str__(self):
        return f"Daily secret {self.pk}"


class Blacklist(models.Model):
    id = models.AutoField(primary_key=True)
    email = models.EmailField(unique=True)
    ip_address = models.GenericIPAddressField()
    banned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "blacklist"

    def __str__(self):
        return f"Blacklist entry {self.pk}"
