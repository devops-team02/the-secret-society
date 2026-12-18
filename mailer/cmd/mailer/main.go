package main

import (
	"encoding/json"
	"log/slog"
	"net/http"
	"net/smtp"
	"os"
)

func sendMail(to, subject, body string) error {
	host := os.Getenv("SMTP_HOST")
	port := os.Getenv("SMTP_PORT")
	user := os.Getenv("SMTP_USER")
	pass := os.Getenv("SMTP_PASS")

	auth := smtp.PlainAuth("", user, pass, host)
	msg := []byte("To: " + to + "\r\nSubject: " + subject + "\r\n\r\n" + body)
	err := smtp.SendMail(host+":"+port, auth, user, []string{to}, msg)
	return err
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
		if err := sendMail(email, req.Subject, req.Text); err != nil {
			slog.Error("send failed", "error", err)
			http.Error(w, "could not send email", http.StatusInternalServerError)
			return
		}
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

	if err := sendMail(req.Email, "Confirm your registration", "Click to confirm: "+req.Link); err != nil {
		slog.Error("send failed", "error", err)
		http.Error(w, "could not send email", http.StatusInternalServerError)
		return
	}

	w.WriteHeader(http.StatusAccepted)
}

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", health)
	mux.HandleFunc("POST /mail/registration", registration)
	mux.HandleFunc("POST /mail/announcement", announcement)

	port := os.Getenv("PORT")
	if port == "" {
		port = "8080"
	}

	logger := slog.New(slog.NewJSONHandler(os.Stdout, nil))
	logger.Info("mailer started", "port", port)
	slog.SetDefault(logger)
	if err := http.ListenAndServe(":"+port, mux); err != nil {
		logger.Error("server stopped", "error", err)
		os.Exit(1)
	}
}
