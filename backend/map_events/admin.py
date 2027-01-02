from django.contrib import admin

from .models import EventAnnouncement, MapEntry, MapEntryParticipant


@admin.register(MapEntry)
class MapEntryAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "latitude",
        "longitude",
        "created_by",
        "created_at",
    )


@admin.register(MapEntryParticipant)
class MapEntryParticipantAdmin(admin.ModelAdmin):
    list_display = ("entry", "user", "joined_at")


@admin.register(EventAnnouncement)
class EventAnnouncementAdmin(admin.ModelAdmin):
    list_display = ("subject", "entry", "status", "created_at")
    list_filter = ("status",)
