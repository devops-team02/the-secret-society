package main

import (
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func fakeSend(t *testing.T, err error) *[]string {
	t.Helper()

	var sentTo []string
	old := sendMail
	sendMail = func(to, subject, templatePath string, data any) error {
		sentTo = append(sentTo, to)
		return err
	}
	t.Cleanup(func() { sendMail = old })

	return &sentTo
}

func TestRegistration(t *testing.T) {
	tests := []struct {
		name     string
		body     string
		smtpErr  error
		wantCode int
		wantSent int
	}{
		{"success", `{"email":"a@test.com","name":"Ann","link":"http://x"}`, nil, http.StatusAccepted, 1},
		{"invalid json", `{bad json`, nil, http.StatusBadRequest, 0},
		{"missing email", `{"link":"http://x"}`, nil, http.StatusBadRequest, 0},
		{"missing link", `{"email":"a@test.com"}`, nil, http.StatusBadRequest, 0},
		{"smtp error", `{"email":"a@test.com","link":"http://x"}`, errors.New("smtp down"), http.StatusInternalServerError, 1},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			sentTo := fakeSend(t, tc.smtpErr)

			req := httptest.NewRequest(http.MethodPost, "/mail/registration", strings.NewReader(tc.body))
			rec := httptest.NewRecorder()
			registration(rec, req)

			if rec.Code != tc.wantCode {
				t.Errorf("status = %d, want %d", rec.Code, tc.wantCode)
			}
			if len(*sentTo) != tc.wantSent {
				t.Errorf("emails sent = %d, want %d", len(*sentTo), tc.wantSent)
			}
		})
	}
}

func TestAnnouncement(t *testing.T) {
	tests := []struct {
		name     string
		body     string
		smtpErr  error
		wantCode int
		wantSent int
	}{
		{"success", `{"emails":["a@test.com","b@test.com"],"subject":"Hi","text":"Meeting"}`, nil, http.StatusAccepted, 2},
		{"invalid json", `{bad json`, nil, http.StatusBadRequest, 0},
		{"no emails", `{"emails":[],"subject":"Hi","text":"Meeting"}`, nil, http.StatusBadRequest, 0},
		{"missing subject", `{"emails":["a@test.com"],"text":"Meeting"}`, nil, http.StatusBadRequest, 0},
		{"missing text", `{"emails":["a@test.com"],"subject":"Hi"}`, nil, http.StatusBadRequest, 0},
		{"smtp error stops loop", `{"emails":["a@test.com","b@test.com"],"subject":"Hi","text":"Meeting"}`, errors.New("smtp down"), http.StatusInternalServerError, 1},
	}

	for _, tc := range tests {
		t.Run(tc.name, func(t *testing.T) {
			sentTo := fakeSend(t, tc.smtpErr)

			req := httptest.NewRequest(http.MethodPost, "/mail/announcement", strings.NewReader(tc.body))
			rec := httptest.NewRecorder()
			announcement(rec, req)

			if rec.Code != tc.wantCode {
				t.Errorf("status = %d, want %d", rec.Code, tc.wantCode)
			}
			if len(*sentTo) != tc.wantSent {
				t.Errorf("emails sent = %d, want %d", len(*sentTo), tc.wantSent)
			}
		})
	}
}
