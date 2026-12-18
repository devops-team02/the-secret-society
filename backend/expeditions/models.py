import uuid

from django.db import models


class Expedition(models.Model):
    class Status(models.TextChoices):
        PLANNED = "PLANNED", "Planned"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    leader = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="led_expeditions"
    )
    map_entry = models.ForeignKey(
        "map_events.MapEntry",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expeditions",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PLANNED,
    )
    starts_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "expeditions"

    def __str__(self):
        return self.title


class ExpeditionParticipant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    expedition = models.ForeignKey(
        Expedition, on_delete=models.CASCADE, related_name="participants"
    )
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="expedition_memberships",
    )
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "expedition_participants"
        unique_together = ("expedition", "user")

    def __str__(self):
        return f"User {self.user_id} in expedition {self.expedition_id}"


class ItemCatalog(models.Model):
    class Rarity(models.TextChoices):
        COMMON = "COMMON", "Common"
        RARE = "RARE", "Rare"
        EPIC = "EPIC", "Epic"
        LEGENDARY = "LEGENDARY", "Legendary"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    rarity = models.CharField(
        max_length=20,
        choices=Rarity.choices,
        default=Rarity.COMMON,
    )
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        db_table = "item_catalog"

    def __str__(self):
        return self.name


class UserCollection(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        "users.User", on_delete=models.CASCADE, related_name="collection_items"
    )
    item = models.ForeignKey(ItemCatalog, on_delete=models.CASCADE)
    found_on_expedition = models.ForeignKey(
        Expedition, on_delete=models.SET_NULL, null=True, blank=True
    )
    acquired_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "user_collections"

    def __str__(self):
        return f"Item {self.item_id} for user {self.user_id}"
