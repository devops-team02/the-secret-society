package main

import (
	"errors"
	"net"
	"net/http"
	"net/http/httptest"
	"net/textproto"
	"strings"
	"testing"
	"time"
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

func TestServer(t *testing.T) {
	t.Setenv("PORT", "")
	server := newServer()
	if server.Addr != ":8080" {
		t.Errorf("default address = %s", server.Addr)
	}
	rec := httptest.NewRecorder()
	server.Handler.ServeHTTP(rec, httptest.NewRequest("GET", "/health", nil))
	if rec.Code != http.StatusOK || rec.Body.String() != "ok" {
		t.Errorf("health = %d %q", rec.Code, rec.Body.String())
	}
}

func TestRegistrationMessage(t *testing.T) {
	data := map[string]string{"Name": "Ann & Max", "Link": "https://example.com/verify"}
	msg, err := buildMessage("from@test.com", "a@test.com", "Welcome", "templates/registration.html", data)
	if err != nil {
		t.Fatal(err)
	}
	for _, want := range []string{
		"From: from@test.com\r\n", "To: a@test.com\r\n", "Subject: Welcome\r\n",
		"Content-Type: text/html", "Ann &amp; Max", `href="https://example.com/verify"`,
	} {
		if !strings.Contains(string(msg), want) {
			t.Errorf("missing %q", want)
		}
	}
}

func TestInvalidMessage(t *testing.T) {
	for _, tc := range []struct{ to, subject, path string }{
		{"a@test.com\nBcc: b@test.com", "Hi", "templates/announcement.html"},
		{"a@test.com", "Hi\r\nBcc: b@test.com", "templates/announcement.html"},
		{"a@test.com", "Hi", "templates/missing.html"},
	} {
		if _, err := buildMessage("from@test.com", tc.to, tc.subject, tc.path, nil); err == nil {
			t.Errorf("expected error for %+v", tc)
		}
	}
}

func TestSMTPInvalidTemplateData(t *testing.T) {
	t.Setenv("SMTP_TIMEOUT", "invalid")
	t.Setenv("SMTP_HOST", "127.0.0.1")
	t.Setenv("SMTP_PORT", "0")
	err := smtpSend("a@test.com", "Hi", "templates/announcement.html", "missing fields")
	if err == nil || !strings.Contains(err.Error(), "Subject") {
		t.Fatalf("expected template error, got %v", err)
	}
}

func TestSMTPInvalidPort(t *testing.T) {
	t.Setenv("SMTP_HOST", "127.0.0.1")
	t.Setenv("SMTP_PORT", "99999")
	err := smtpSend("a@test.com", "Hi", "templates/announcement.html", nil)
	var opErr *net.OpError
	if !errors.As(err, &opErr) {
		t.Fatalf("expected connection error, got %v", err)
	}
}

func TestSMTPSend(t *testing.T) {
	for _, stage := range []string{"success", "greeting", "STARTTLS", "AUTH", "MAIL", "RCPT", "DATA", "body"} {
		t.Run(stage, func(t *testing.T) {
			testSMTPDelivery(t, stage)
		})
	}
}

func testSMTPDelivery(t *testing.T, stage string) {
	t.Helper()
	listener, err := net.ListenTCP("tcp4", &net.TCPAddr{IP: net.IPv4(127, 0, 0, 1)})
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = listener.Close() }()
	deadline := time.Now().Add(5 * time.Second)
	if err := listener.SetDeadline(deadline); err != nil {
		t.Fatal(err)
	}
	host, port, _ := net.SplitHostPort(listener.Addr().String())
	t.Setenv("SMTP_HOST", host)
	t.Setenv("SMTP_PORT", port)
	t.Setenv("SMTP_USER", "from@test.com")
	t.Setenv("SMTP_PASS", "test")
	t.Setenv("SMTP_TIMEOUT", "5s")

	result := make(chan error, 1)
	go func() {
		data := map[string]string{"Subject": "News", "Text": "Meeting at noon"}
		result <- smtpSend("a@test.com", "News", "templates/announcement.html", data)
	}()

	conn, err := listener.Accept()
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = conn.Close() }()
	if err := conn.SetDeadline(deadline); err != nil {
		t.Fatal(err)
	}
	smtp := textproto.NewConn(conn)
	reply := func(line string) {
		t.Helper()
		if err := smtp.PrintfLine("%s", line); err != nil {
			t.Fatal(err)
		}
	}
	expect := func(command string) {
		t.Helper()
		line, err := smtp.ReadLine()
		if err != nil || !strings.HasPrefix(line, command) {
			t.Fatalf("expected %q, got %q (%v)", command, line, err)
		}
	}

	hello := "250-localhost\r\n250 AUTH PLAIN"
	if stage == "STARTTLS" {
		hello = "250-localhost\r\n250 STARTTLS"
	}
	for _, step := range []struct{ name, command, response string }{
		{"greeting", "", "220 localhost"},
		{"EHLO", "EHLO ", hello},
		{"STARTTLS", "STARTTLS", ""},
		{"AUTH", "AUTH PLAIN ", "235 OK"},
		{"MAIL", "MAIL FROM:<from@test.com>", "250 OK"},
		{"RCPT", "RCPT TO:<a@test.com>", "250 OK"},
		{"DATA", "DATA", "354 Send message"},
		{"body", "", "250 OK"},
		{"QUIT", "QUIT", "221 Bye"},
	} {
		if step.name == "STARTTLS" && stage != "STARTTLS" {
			continue
		}
		if step.command != "" {
			expect(step.command)
		}
		if step.name == "body" {
			msg, err := smtp.ReadDotBytes()
			if err != nil || !strings.Contains(string(msg), "Meeting at noon") {
				t.Fatalf("unexpected message: %s (%v)", msg, err)
			}
		}
		if step.name == stage {
			reply("550 Rejected")
			_ = conn.Close()
			var rejection *textproto.Error
			if err := <-result; !errors.As(err, &rejection) || rejection.Code != 550 {
				t.Fatalf("expected SMTP rejection, got %v", err)
			}
			return
		}
		reply(step.response)
	}
	if err := <-result; err != nil {
		t.Fatal(err)
	}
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
