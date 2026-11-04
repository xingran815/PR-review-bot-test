// Package notifier e-mails library members about their loans.
package notifier

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"time"
)

// Message is one e-mail for the mail service.
type Message struct {
	To      string `json:"to"`
	Subject string `json:"subject"`
	Body    string `json:"body"`
}

// Sender delivers messages. *Mailer is the production implementation.
type Sender interface {
	Send(ctx context.Context, msg Message) error
}

// Mailer posts messages to the mail service's HTTP API.
type Mailer struct {
	BaseURL string
	Token   string
	Client  *http.Client
}

// NewMailer returns a Mailer with a 10-second request timeout.
func NewMailer(baseURL, token string) *Mailer {
	return &Mailer{
		BaseURL: baseURL,
		Token:   token,
		Client:  &http.Client{Timeout: 10 * time.Second},
	}
}

// Send delivers one message. Any answer other than 2xx is an error.
func (m *Mailer) Send(ctx context.Context, msg Message) error {
	payload, err := json.Marshal(msg)
	if err != nil {
		return fmt.Errorf("encode message: %w", err)
	}
	req, err := http.NewRequestWithContext(ctx, http.MethodPost, m.BaseURL+"/v1/messages", bytes.NewReader(payload))
	if err != nil {
		return fmt.Errorf("build request: %w", err)
	}
	req.Header.Set("Content-Type", "application/json")
	req.Header.Set("Authorization", "Bearer "+m.Token)
	resp, err := m.Client.Do(req)
	if err != nil {
		return fmt.Errorf("send to %s: %w", msg.To, err)
	}
	defer resp.Body.Close()
	if resp.StatusCode/100 != 2 {
		detail, _ := io.ReadAll(io.LimitReader(resp.Body, 512))
		return fmt.Errorf("mail service answered %s: %s", resp.Status, bytes.TrimSpace(detail))
	}
	_, _ = io.Copy(io.Discard, resp.Body)
	return nil
}
