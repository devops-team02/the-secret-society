import json
import logging
import os
import threading
import urllib.request

from django.contrib.auth import get_user_model
from django.db import transaction

logger = logging.getLogger(__name__)
User = get_user_model()


def _post_to_mailer(emails, subject, text):
    mailer_url = os.getenv("MAILER_URL", "").strip()
    if not mailer_url:
        return

    body = json.dumps(
        {"emails": emails, "subject": subject, "text": text}
    ).encode()
    req = urllib.request.Request(
        f"{mailer_url.rstrip('/')}/mail/announcement",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60):
            pass
    except Exception as exc:
        logger.warning("Announcement email failed: %s", exc)


def send_announcement(emails, subject, text):
    emails = list(emails)
    if not emails:
        return

    def start():
        threading.Thread(
            target=_post_to_mailer,
            args=(emails, subject, text),
            daemon=True,
        ).start()

    transaction.on_commit(start)


def _event_text(entry):
    when = (
        entry.event_date.strftime("%d.%m.%Y %H:%M")
        if entry.event_date
        else "date not set"
    )
    text = f"{entry.title} ({when})"
    if entry.description:
        text += f": {entry.description}"
    return text


def participant_emails(entry):
    return list(
        User.objects.filter(
            map_event_participations__entry=entry,
            wants_announcements=True,
        )
        .exclude(pk=entry.created_by_id)
        .values_list("email", flat=True)
    )


def announce_new_event(entry):
    emails = (
        User.objects.filter(is_email_verified=True, wants_announcements=True)
        .exclude(pk=entry.created_by_id)
        .values_list("email", flat=True)
    )
    send_announcement(emails, f"New event: {entry.title}", _event_text(entry))


def announce_event_changed(entry):
    send_announcement(
        participant_emails(entry),
        f"Event updated: {entry.title}",
        _event_text(entry),
    )


def announce_event_cancelled(entry, emails):
    send_announcement(
        emails,
        f"Event cancelled: {entry.title}",
        f"The event {entry.title} was cancelled.",
    )
