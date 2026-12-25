FROM golang:1.27-alpine AS build

WORKDIR /src
COPY . .
RUN go build -o /mailer ./cmd/mailer

FROM alpine:3.24

COPY --from=build /mailer /mailer
COPY --from=build /src/cmd/mailer/templates /cmd/mailer/templates

USER nobody
EXPOSE 8080

HEALTHCHECK --interval=10s --timeout=5s --retries=5 \
    CMD wget -q -O /dev/null http://127.0.0.1:8080/health

CMD ["/mailer"]
