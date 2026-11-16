package notifier

import (
	"context"
	"testing"
	"time"
)

func TestSendOverdueReminders(t *testing.T) {
	now := day(2026, 3, 20).Add(9 * time.Hour)
	store := &fakeStore{loans: []Loan{
		{ID: 1, MemberName: "Ada", MemberEmail: "ada@example.org", Title: "Dune", DueOn: day(2026, 3, 16)},
		{ID: 2, MemberName: "Grace", MemberEmail: "grace@example.org", Title: "Emma", DueOn: day(2026, 3, 20)},
		{ID: 3, MemberName: "Alan", MemberEmail: "alan@example.org", Title: "Ulysses", DueOn: day(2026, 3, 1)},
	}}
	sender := &fakeSender{}

	sent, err := SendOverdueReminders(context.Background(), store, sender, now)
	if err != nil {
		t.Fatal(err)
	}
	if sent != 2 || len(sender.sent) != 2 {
		t.Fatalf("sent %d: %+v", sent, sender.sent)
	}
	if sender.sent[0].To != "ada@example.org" || sender.sent[1].To != "alan@example.org" {
		t.Fatalf("recipients: %+v", sender.sent)
	}
	if !store.hasNotice(1, "overdue") || store.hasNotice(2, "overdue") {
		t.Fatalf("notices: %+v", store.notices)
	}
}
