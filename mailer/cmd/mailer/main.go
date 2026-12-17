package main

import (
	"encoding/json"
	"log/slog"
	"net/http"
	"os"
)

func health(w http.ResponseWriter, r *http.Request) {
	w.Write([]byte("ok"))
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
	slog.Info("registration email", "email", req.Email)
	w.WriteHeader(http.StatusAccepted)
}

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", health)
	mux.HandleFunc("POST /mail/registration", registration)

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
