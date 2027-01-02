import json
import os
import secrets
import urllib.error
import urllib.request
from datetime import timedelta

import boto3
from botocore.exceptions import ClientError
from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import (
    require_GET,
    require_http_methods,
    require_POST,
)

from .models import EmailVerification

User = get_user_model()

TOKEN_LIFETIME = timedelta(hours=24)
MAX_AVATAR_SIZE = 5 * 1024 * 1024  # 5 MB
ALLOWED_AVATAR_TYPES = {
    "image/png": "png",
    "image/jpeg": "jpg",
    "image/webp": "webp",
}


class MailerError(Exception):
    pass


def get_s3_client():
    kwargs = {"region_name": settings.S3_REGION}
    if settings.S3_ENDPOINT_URL:
        kwargs["endpoint_url"] = settings.S3_ENDPOINT_URL
    if settings.S3_ACCESS_KEY and settings.S3_SECRET_KEY:
        kwargs["aws_access_key_id"] = settings.S3_ACCESS_KEY
        kwargs["aws_secret_access_key"] = settings.S3_SECRET_KEY
    return boto3.client("s3", **kwargs)


def avatar_url(user):
    if not user.avatar_key:
        return None
    return f"{settings.S3_PUBLIC_URL}/{user.avatar_key}"


def send_registration_email(email, name, link):
    mailer_url = os.getenv("MAILER_URL", "http://mailer:8080")
    body = json.dumps({"email": email, "name": name, "link": link}).encode()
    req = urllib.request.Request(
        f"{mailer_url}/mail/registration",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            if resp.status != 202:
                raise MailerError(f"mailer returned {resp.status}")
    except urllib.error.URLError as e:
        raise MailerError(str(e)) from e


@require_POST
def register(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    display_name = (data.get("display_name") or "").strip()

    if not email or not password or not display_name:
        return JsonResponse(
            {"error": "email, password and display_name are required"},
            status=400,
        )

    if User.objects.filter(email=email).exists():
        return JsonResponse(
            {
                "error": "This email is already registered. Please log in.",
                "code": "email_exists",
            },
            status=409,
        )

    if User.objects.filter(display_name__iexact=display_name).exists():
        return JsonResponse(
            {"error": "This name is already taken.", "code": "name_taken"},
            status=409,
        )

    try:
        validate_password(password, user=User(email=email))
    except ValidationError as e:
        return JsonResponse({"error": e.messages[0]}, status=400)

    token = secrets.token_urlsafe(32)
    app_url = os.getenv("APP_URL", "http://localhost")
    link = f"{app_url}/api/auth/verify/?token={token}"

    try:
        with transaction.atomic():
            user = User(username=email, email=email, display_name=display_name)
            user.set_password(password)
            user.save()
            EmailVerification.objects.create(
                user=user,
                token=token,
                expires_at=timezone.now() + TOKEN_LIFETIME,
            )
            send_registration_email(email, display_name, link)
    except MailerError:
        return JsonResponse({"error": "could not send email"}, status=502)

    return JsonResponse({"status": "check your email"}, status=201)


@require_GET
def verify_email(request):
    token = request.GET.get("token", "")
    verification = (
        EmailVerification.objects.select_related("user")
        .filter(token=token, is_verified=False)
        .first()
    )

    if verification is None:
        return JsonResponse({"error": "invalid token"}, status=400)

    if verification.expires_at < timezone.now():
        return JsonResponse({"error": "token expired"}, status=400)

    with transaction.atomic():
        verification.is_verified = True
        verification.save()
        verification.user.is_email_verified = True
        verification.user.save()

    login(request, verification.user)
    return redirect("/")


def user_data(user):
    return {
        "id": str(user.id),
        "email": user.email,
        "display_name": user.display_name,
        "rank": user.rank,
        "wants_announcements": user.wants_announcements,
        "avatar_url": avatar_url(user),
    }


@require_POST
def login_view(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    user = authenticate(request, username=email, password=password)
    if user is None:
        return JsonResponse({"error": "Wrong email or password."}, status=401)

    if not user.is_email_verified:
        return JsonResponse(
            {"error": "Please confirm your email first."}, status=403
        )

    login(request, user)
    return JsonResponse(user_data(user))


@require_POST
def logout_view(request):
    logout(request)
    return JsonResponse({"status": "logged out"})


@ensure_csrf_cookie
@require_GET
def csrf(request):
    return JsonResponse({"status": "ok"})


@require_GET
def me(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "not logged in"}, status=401)
    return JsonResponse(user_data(request.user))


@require_http_methods(["PATCH"])
def update_profile(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "not logged in"}, status=401)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "invalid json"}, status=400)

    fields = []

    if "display_name" in data:
        display_name = str(data["display_name"] or "").strip()
        if not display_name:
            return JsonResponse({"error": "Name can't be empty."}, status=400)
        if len(display_name) > 50:
            return JsonResponse(
                {"error": "Name must be 50 characters or less."}, status=400
            )

        taken = (
            User.objects.filter(display_name__iexact=display_name)
            .exclude(pk=request.user.pk)
            .exists()
        )
        if taken:
            return JsonResponse(
                {"error": "This name is already taken.", "code": "name_taken"},
                status=409,
            )
        request.user.display_name = display_name
        fields.append("display_name")

    if "wants_announcements" in data:
        if not isinstance(data["wants_announcements"], bool):
            return JsonResponse({"error": "must be a boolean"}, status=400)
        else:
            request.user.wants_announcements = data["wants_announcements"]
            fields.append("wants_announcements")

    if not fields:
        return JsonResponse({"error": "Nothing to update."}, status=400)

    request.user.save(update_fields=fields)
    return JsonResponse(user_data(request.user))


@require_http_methods(["POST", "DELETE"])
def upload_avatar(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "not logged in"}, status=401)

    s3 = get_s3_client()
    bucket = settings.S3_BUCKET

    if request.method == "DELETE":
        old_key = request.user.avatar_key
        if old_key:
            try:
                s3.delete_object(Bucket=bucket, Key=old_key)
            except ClientError:
                pass
            request.user.avatar_key = ""
            request.user.save(update_fields=["avatar_key"])
        return JsonResponse(user_data(request.user))

    avatar = request.FILES.get("avatar")
    if not avatar:
        return JsonResponse({"error": "No file uploaded."}, status=400)

    ext = ALLOWED_AVATAR_TYPES.get(avatar.content_type)
    if not ext:
        return JsonResponse(
            {"error": "Only PNG, JPEG, and WEBP images are allowed."},
            status=400,
        )

    if avatar.size > MAX_AVATAR_SIZE:
        return JsonResponse(
            {"error": "Image size must be 5 MB or less."},
            status=400,
        )

    try:
        s3.head_bucket(Bucket=bucket)
    except ClientError:
        s3.create_bucket(Bucket=bucket)

    old_key = request.user.avatar_key
    new_key = f"{request.user.id}_{secrets.token_hex(4)}.{ext}"

    s3.upload_fileobj(
        avatar.file,
        bucket,
        new_key,
        ExtraArgs={"ContentType": avatar.content_type},
    )

    if old_key and old_key != new_key:
        try:
            s3.delete_object(Bucket=bucket, Key=old_key)
        except ClientError:
            pass

    request.user.avatar_key = new_key
    request.user.save(update_fields=["avatar_key"])
    return JsonResponse(user_data(request.user))
