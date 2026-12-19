# Mailer

A small Go service that sends registration and announcement emails.

## Run locally

Create `mailer/.env`:

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=teamunix2@gmail.com
SMTP_PASS=pqfxfjdfochsphbb
```

```
cd mailer
set -a; source .env; set +a
go run ./cmd/mailer
```

The service runs on port `8080`. Set `PORT` to change it.

## Endpoints

| Method | Path                 | Body                                                   |
|--------|----------------------|--------------------------------------------------------|
| GET    | `/health`            | none                                                   |
| POST   | `/mail/registration` | `{"email": "...", "link": "..."}`                      |
| POST   | `/mail/announcement` | `{"emails": ["..."], "subject": "...", "text": "..."}` |

Both POST endpoints return `202` if the email was sent, `400` for a bad request, and `500` if sending failed.

## Example

```
curl -X POST localhost:8080/mail/registration -d '{"email":"you@gmail.com","link":"http://localhost/confirm"}'
```
