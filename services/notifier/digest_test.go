package notifier

import (
	"context"
	"errors"
	"testing"
	"time"
)

var errSendFailed = errors.New("send failed")

func day(y int, m time.Month, d int) time.Time {
	return time.Date(y, m, d, 0, 0, 0, 0, time.UTC)
}

func TestSendDueSoon(t *testing.T) {
	now := day(2026, 3, 2).Add(9 * time.Hour)
	store := &fakeStore{loans: []Loan{
		{ID: 1, MemberName: "Ada", MemberEmail: "ada@example.org", Title: "Dune", DueOn: day(2026, 3, 3)},
		{ID: 2, MemberName: "Grace", MemberEmail: "grace@example.org", Title: "The Hobbit", DueOn: day(2026, 3, 10)},
		{ID: 3, MemberName: "Alan", MemberEmail: "alan@example.org", Title: "Emma", DueOn: day(2026, 3, 4)},
	}}
	sender := &fakeSender{failFor: map[string]bool{"alan@example.org": true}}

	sent, err := SendDueSoon(context.Background(), store, sender, now)
	if err != nil {
		t.Fatal(err)
	}
	if sent != 1 || len(sender.sent) != 1 || sender.sent[0].To != "ada@example.org" {
		t.Fatalf("sent %d: %+v", sent, sender.sent)
	}
	if !store.hasNotice(1, "due-soon") || store.hasNotice(3, "due-soon") {
		t.Fatalf("notices: %+v", store.notices)
	}

	// A second run the same day sends nothing new to Ada; Alan is retried.
	sender.failFor = nil
	sent, err = SendDueSoon(context.Background(), store, sender, now)
	if err != nil {
		t.Fatal(err)
	}
	if sent != 1 || sender.sent[1].To != "alan@example.org" {
		t.Fatalf("second run sent %d: %+v", sent, sender.sent)
	}
}
