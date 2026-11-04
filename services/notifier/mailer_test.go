package notifier

import (
	"context"
	"encoding/json"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestMailerSend(t *testing.T) {
	var got Message
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path != "/v1/messages" || r.Header.Get("Authorization") != "Bearer secret" {
			http.Error(w, "bad request", http.StatusBadRequest)
			return
		}
		if err := json.NewDecoder(r.Body).Decode(&got); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		w.WriteHeader(http.StatusAccepted)
	}))
	defer srv.Close()

	m := NewMailer(srv.URL, "secret")
	msg := Message{To: "ada@example.org", Subject: "Hi", Body: "Hello"}
	if err := m.Send(context.Background(), msg); err != nil {
		t.Fatal(err)
	}
	if got != msg {
		t.Fatalf("server got %+v", got)
	}
}

func TestMailerSendError(t *testing.T) {
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		http.Error(w, "mailbox full", http.StatusServiceUnavailable)
	}))
	defer srv.Close()

	err := NewMailer(srv.URL, "t").Send(context.Background(), Message{To: "x@example.org"})
	if err == nil || !strings.Contains(err.Error(), "mailbox full") {
		t.Fatalf("err = %v", err)
	}
}
