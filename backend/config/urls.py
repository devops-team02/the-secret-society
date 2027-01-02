from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import include, path

from map_events.views import (
    get_list_participant_map_event,
    join_map_event,
    leave_map_event,
    map_event_detail,
    map_events_list_create,
)
from users.views import (
    csrf,
    login_view,
    logout_view,
    me,
    register,
    update_profile,
    upload_avatar,
    verify_email,
)


def health_check(request):
    return JsonResponse({"status": "ok"})


def health_db(request):
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            cursor.fetchone()
    except Exception:
        return JsonResponse(
            {"status": "down", "database": "unreachable"}, status=503
        )

    return JsonResponse({"status": "ok", "database": "ok"})


urlpatterns = [
    path("", include("django_prometheus.urls")),
    path("admin/", admin.site.urls),
    path("health", health_check),
    path("api/health/", health_check, name="health-check"),
    path("api/health-db/", health_db, name="health-db"),
    path("api/auth/register/", register, name="register"),
    path("api/auth/profile/", update_profile, name="update-profile"),
    path("api/auth/avatar/", upload_avatar, name="upload-avatar"),
    path("api/auth/verify/", verify_email, name="verify-email"),
    path("api/auth/csrf/", csrf, name="csrf"),
    path("api/auth/login/", login_view, name="login"),
    path("api/auth/logout/", logout_view, name="logout"),
    path("api/auth/me/", me, name="me"),
    path("api/map/events/", map_events_list_create, name="map-events"),
    path(
        "api/map/events/<uuid:entry_id>/",
        map_event_detail,
        name="map-event-detail",
    ),
    path(
        "api/map/events/<uuid:entry_id>/join/",
        join_map_event,
        name="map-event-join",
    ),
    path(
        "api/map/events/<uuid:entry_id>/leave/",
        leave_map_event,
        name="map-event-leave",
    ),
    path(
        "api/map/events/<uuid:entry_id>/list-participant/",
        get_list_participant_map_event,
        name="get_list_participant_map_event",
    ),
]
