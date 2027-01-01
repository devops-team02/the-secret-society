import json
from decimal import Decimal, InvalidOperation

from django.db.models import Count
from django.http import HttpResponse, JsonResponse
from django.utils.dateparse import parse_datetime
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import EventAnnouncement, MapEntry, MapEntryParticipant
from .notifications import (
    announce_event_cancelled,
    announce_event_changed,
    announce_new_event,
    participant_emails,
)


def _serialize_announcement(announcement):
    if announcement is None:
        return None
    return {
        "status": announcement.status,
        "error": announcement.error,
        "created_at": announcement.created_at.isoformat(),
    }


def _latest_announcement(entry, user):
    if not user.is_authenticated or entry.created_by_id != user.id:
        return None
    return entry.announcements.first()


def _serialize_entry(
    entry: MapEntry,
    participant_count: int | None = None,
    is_joined: bool = False,
    announcement=None,
):
    count = (
        participant_count
        if participant_count is not None
        else entry.participants.count()
    )
    return {
        "id": str(entry.id),
        "title": entry.title,
        "description": entry.description,
        "latitude": float(entry.latitude),
        "longitude": float(entry.longitude),
        "event_date": entry.event_date.isoformat()
        if entry.event_date
        else None,
        "created_by": {
            "id": str(entry.created_by_id),
            "display_name": entry.created_by.display_name,
        },
        "participant_count": count,
        "is_joined": is_joined,
        "created_at": entry.created_at.isoformat(),
        "announcement": _serialize_announcement(announcement),
    }


@csrf_exempt
@require_http_methods(["GET", "POST"])
def map_events_list_create(request):
    if request.method == "GET":
        entries = (
            MapEntry.objects.select_related("created_by")
            .annotate(participant_count=Count("participants"))
            .all()
        )

        joined_ids = set()
        latest = {}
        if request.user.is_authenticated:
            joined_ids = set(
                MapEntryParticipant.objects.filter(
                    user=request.user
                ).values_list("entry_id", flat=True)
            )
            for announcement in EventAnnouncement.objects.filter(
                entry__created_by=request.user
            ):
                latest.setdefault(announcement.entry_id, announcement)

        data = [
            _serialize_entry(
                entry,
                participant_count=entry.participant_count,
                is_joined=entry.id in joined_ids,
                announcement=latest.get(entry.id),
            )
            for entry in entries
        ]
        return JsonResponse({"events": data}, status=200)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        body = json.loads(request.body.decode("utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    title = (body.get("title") or "").strip()
    if not title:
        return JsonResponse({"error": "title is required"}, status=400)

    try:
        latitude = Decimal(str(body.get("latitude")))
        longitude = Decimal(str(body.get("longitude")))
    except (InvalidOperation, TypeError):
        return JsonResponse(
            {"error": "Valid latitude and longitude are required"}, status=400
        )

    event_date = None
    raw_date = body.get("event_date")
    if raw_date:
        event_date = parse_datetime(raw_date)
        if event_date is None:
            return JsonResponse(
                {"error": "Invalid event_date format (use ISO 8601)"},
                status=400,
            )

    entry = MapEntry.objects.create(
        title=title,
        description=(body.get("description") or "").strip(),
        latitude=latitude,
        longitude=longitude,
        event_date=event_date,
        created_by=request.user,
    )

    announcement = announce_new_event(entry)
    return JsonResponse(
        _serialize_entry(entry, participant_count=0, announcement=announcement),
        status=201,
    )


def _parse_event_fields(body):
    if not isinstance(body, dict):
        raise ValueError("JSON object expected")

    fields = {}
    if "title" in body:
        title = str(body["title"] or "").strip()
        if not title:
            raise ValueError("title is required")
        if len(title) > 150:
            raise ValueError("title is too long (max 150 characters)")
        fields["title"] = title

    if "description" in body:
        fields["description"] = str(body["description"] or "").strip()

    for name, limit in (("latitude", 90), ("longitude", 180)):
        if name in body:
            try:
                value = Decimal(str(body[name]))
                valid = abs(value) <= limit
            except InvalidOperation:
                valid = False
            if not valid:
                raise ValueError(f"Valid {name} is required")
            fields[name] = value

    if "event_date" in body:
        event_date = None
        if body["event_date"]:
            event_date = parse_datetime(str(body["event_date"]))
            if event_date is None:
                raise ValueError("Invalid event_date format (use ISO 8601)")
        fields["event_date"] = event_date

    return fields


def _is_joined(entry, user):
    return (
        user.is_authenticated and entry.participants.filter(user=user).exists()
    )


@csrf_exempt
@require_http_methods(["GET", "PATCH", "DELETE"])
def map_event_detail(request, entry_id):
    try:
        entry = MapEntry.objects.select_related("created_by").get(id=entry_id)
    except MapEntry.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    if request.method == "GET":
        is_joined = _is_joined(entry, request.user)
        return JsonResponse(
            _serialize_entry(
                entry,
                is_joined=is_joined,
                announcement=_latest_announcement(entry, request.user),
            ),
            status=200,
        )

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)
    if entry.created_by_id != request.user.id:
        return JsonResponse(
            {"error": "Only the creator can change this event"}, status=403
        )

    if request.method == "DELETE":
        emails = participant_emails(entry)
        announce_event_cancelled(entry, emails)
        entry.delete()
        return HttpResponse(status=204)

    try:
        body = json.loads(request.body)
    except ValueError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    try:
        fields = _parse_event_fields(body)
    except ValueError as exc:
        return JsonResponse({"error": str(exc)}, status=400)

    for name, value in fields.items():
        setattr(entry, name, value)
    entry.save()
    if fields:
        announcement = announce_event_changed(entry)
    else:
        announcement = _latest_announcement(entry, request.user)
    is_joined = _is_joined(entry, request.user)
    return JsonResponse(
        _serialize_entry(entry, is_joined=is_joined, announcement=announcement),
        status=200,
    )


@csrf_exempt
@require_http_methods(["POST"])
def join_map_event(request, entry_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        entry = MapEntry.objects.select_related("created_by").get(id=entry_id)
    except MapEntry.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    _, created = MapEntryParticipant.objects.get_or_create(
        entry=entry,
        user=request.user,
    )
    if not created:
        return JsonResponse({"error": "Already joined"}, status=409)

    return JsonResponse(_serialize_entry(entry, is_joined=True), status=201)


@csrf_exempt
@require_http_methods(["DELETE"])
def leave_map_event(request, entry_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    try:
        entry = MapEntry.objects.select_related("created_by").get(id=entry_id)
    except MapEntry.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    deleted_count, _ = MapEntryParticipant.objects.filter(
        entry=entry,
        user=request.user,
    ).delete()
    if deleted_count == 0:
        return JsonResponse({"error": "Not a participant"}, status=404)

    return JsonResponse(_serialize_entry(entry), status=200)


@csrf_exempt
@require_http_methods(["GET"])
def get_list_participant_map_event(request, entry_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    if not MapEntry.objects.filter(id=entry_id).exists():
        return JsonResponse({"error": "Event not found"}, status=404)

    participants = (
        MapEntryParticipant.objects.filter(entry_id=entry_id)
        .select_related("user")
        .order_by("joined_at")
    )
    data = [
        {
            "id": str(p.user_id),
            "display_name": p.user.display_name,
            "joined_at": p.joined_at.isoformat(),
        }
        for p in participants
    ]
    return JsonResponse({"participants": data})
