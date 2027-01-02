package main

import (
	"bytes"
	"context"
	"crypto/tls"
	"encoding/json"
	"fmt"
	"html/template"
	"log/slog"
	"net"
	"net/http"
	"net/smtp"
	"os"
	"os/signal"
	"strings"
	"syscall"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promauto"
	"github.com/prometheus/client_golang/prometheus/promhttp"
)

// label "type" is registration or announcement
var emailsSent = promauto.NewCounterVec(prometheus.CounterOpts{
	Name: "mailer_emails_sent_total",
	Help: "Number of sent emails",
}, []string{"type"})

var emailsFailed = promauto.NewCounterVec(prometheus.CounterOpts{
	Name: "mailer_emails_failed_total",
	Help: "Number of emails that were not sent because of an error",
}, []string{"type"})

var sendDuration = promauto.NewHistogramVec(prometheus.HistogramOpts{
	Name: "mailer_email_send_duration_seconds",
	Help: "Time to send one email in seconds",
}, []string{"type"})

func buildMessage(user, to, subject, templatePath string, data any) ([]byte, error) {
	if strings.ContainsAny(to, "\r\n") || strings.ContainsAny(subject, "\r\n") {
		return nil, fmt.Errorf("invalid header characters in to or subject")
	}

	t, err := template.ParseFiles(templatePath)
	if err != nil {
		return nil, err
	}

	var body bytes.Buffer

	headers := "MIME-Version: 1.0\r\nContent-Type: text/html; charset=\"UTF-8\""

	fmt.Fprintf(&body, "From: %s\r\nTo: %s\r\nSubject: %s\r\n%s\r\n\r\n", user, to, subject, headers)

	if err := t.Execute(&body, data); err != nil {
		return nil, err
	}

	return body.Bytes(), nil
}

var sendMail = smtpSend

func smtpSend(to, subject, templatePath string, data any) error {
	host := os.Getenv("SMTP_HOST")
	port := os.Getenv("SMTP_PORT")
	user := os.Getenv("SMTP_USER")
	pass := os.Getenv("SMTP_PASS")

	timeout := 10 * time.Second
	if val := os.Getenv("SMTP_TIMEOUT"); val != "" {
		if d, err := time.ParseDuration(val); err == nil {
			timeout = d
		} else {
			slog.Warn("invalid SMTP_TIMEOUT, using default 10s", "value", val, "error", err)
		}
	}

	msg, err := buildMessage(user, to, subject, templatePath, data)
	if err != nil {
		return err
	}

	addr := host + ":" + port
	conn, err := net.DialTimeout("tcp", addr, timeout)
	if err != nil {
		return err
	}
	if err := conn.SetDeadline(time.Now().Add(timeout)); err != nil {
		_ = conn.Close()
		return err
	}

	c, err := smtp.NewClient(conn, host)
	if err != nil {
		_ = conn.Close()
		return err
	}

	quit := false
	defer func() {
		if !quit {
			if err := c.Close(); err != nil {
				slog.Warn("closing smtp client failed", "error", err)
			}
		}
	}()

	if ok, _ := c.Extension("STARTTLS"); ok {
		if err := c.StartTLS(&tls.Config{ServerName: host}); err != nil {
			return err
		}
	}

	auth := smtp.PlainAuth("", user, pass, host)
	if err := c.Auth(auth); err != nil {
		return err
	}
	if err := c.Mail(user); err != nil {
		return err
	}
	if err := c.Rcpt(to); err != nil {
		return err
	}

	w, err := c.Data()
	if err != nil {
		return err
	}
	if _, err := w.Write(msg); err != nil {
		return err
	}
	if err := w.Close(); err != nil {
		return err
	}

	quit = true
	return c.Quit()
}

func health(w http.ResponseWriter, r *http.Request) {
	if _, err := w.Write([]byte("ok")); err != nil {
		slog.Error("writing health response failed", "error", err)
	}
}

func announcement(w http.ResponseWriter, r *http.Request) {
	type announcementRequest struct {
		Emails  []string `json:"emails"`
		Subject string   `json:"subject"`
		Text    string   `json:"text"`
	}
	var req announcementRequest

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid json", http.StatusBadRequest)
		return
	}

	if len(req.Emails) == 0 || req.Subject == "" || req.Text == "" {
		http.Error(w, "email, subject, and message are required", http.StatusBadRequest)
		return
	}

	for _, email := range req.Emails {
		if err := sendWithMetrics("announcement", email, req.Subject, "cmd/mailer/templates/announcement.html", req); err != nil {
			slog.Error("send failed", "error", err)
			http.Error(w, "could not send email", http.StatusInternalServerError)
			return
		}
		slog.Info("announcement email sent", "to", email, "subject", req.Subject)
	}

	w.WriteHeader(http.StatusAccepted)
}

func registration(w http.ResponseWriter, r *http.Request) {
	type registrationRequest struct {
		Email string `json:"email"`
		Name  string `json:"name"`
		Link  string `json:"link"`
	}
	var req registrationRequest

	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		http.Error(w, "invalid json", http.StatusBadRequest)
		return
	}

	if req.Email == "" || req.Link == "" {
		http.Error(w, "email and link are required", http.StatusBadRequest)
		return
	}

	if err := sendWithMetrics("registration", req.Email, "Confirm your registration", "cmd/mailer/templates/registration.html", req); err != nil {
		slog.Error("send failed", "error", err)
		http.Error(w, "could not send email", http.StatusInternalServerError)
		return
	}
	slog.Info("registration email sent", "to", req.Email)

	w.WriteHeader(http.StatusAccepted)
}

func sendWithMetrics(emailType, to, subject, templatePath string, data any) error {
	start := time.Now()
	err := sendMail(to, subject, templatePath, data)
	sendDuration.WithLabelValues(emailType).Observe(time.Since(start).Seconds())

	if err != nil {
		emailsFailed.WithLabelValues(emailType).Inc()
		return err
	}

	emailsSent.WithLabelValues(emailType).Inc()
	return nil
}

func newServer() *http.Server {
	// show counters as 0 before the first email, otherwise they are missing in Prometheus
	emailsSent.WithLabelValues("registration")
	emailsSent.WithLabelValues("announcement")
	emailsFailed.WithLabelValues("registration")
	emailsFailed.WithLabelValues("announcement")

	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", health)
	mux.Handle("GET /metrics", promhttp.Handler())
	mux.HandleFunc("POST /mail/registration", registration)
	mux.HandleFunc("POST /mail/announcement", announcement)

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	return &http.Server{
		Addr:              ":" + port,
		Handler:           mux,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      15 * time.Second,
	}
}

func main() {
	logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	slog.SetDefault(logger)
	server := newServer()
	go func() {
		logger.Info("mailer started", "port", strings.TrimPrefix(server.Addr, ":"))

		err := server.ListenAndServe()
		if err != nil && err != http.ErrServerClosed {
			logger.Error("server failed", "error", err)
			os.Exit(1)
		}
	}()

	stopSignal := make(chan os.Signal, 1)
	signal.Notify(stopSignal, syscall.SIGINT, syscall.SIGTERM)
	<-stopSignal

	logger.Info("shutting down gracefully")
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()

	err := server.Shutdown(ctx)
	if err != nil {
		logger.Error("shutdown failed", "error", err)
		os.Exit(1)
	}

	logger.Info("mailer stopped")
}
