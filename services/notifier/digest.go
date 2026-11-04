package notifier

import (
	"context"
	"fmt"
	"log/slog"
	"time"
)

// DueSoonDays is how many days ahead the due-soon digest looks.
const DueSoonDays = 2

// SendDueSoon e-mails every member with a loan due within DueSoonDays and
// records a notice for each e-mail the mail service accepted. It returns the
// number of e-mails sent.
func SendDueSoon(ctx context.Context, store Store, sender Sender, now time.Time) (int, error) {
	from := startOfDay(now)
	to := from.AddDate(0, 0, DueSoonDays+1)
	loans, err := store.DueBetween(ctx, from, to)
	if err != nil {
		return 0, fmt.Errorf("load loans due soon: %w", err)
	}
	sent := 0
	for _, loan := range loans {
		if err := sender.Send(ctx, dueSoonMessage(loan)); err != nil {
			slog.WarnContext(ctx, "due-soon e-mail failed", "loan", loan.ID, "err", err)
			continue
		}
		if err := store.MarkNotified(ctx, loan.ID, "due-soon", now); err != nil {
			return sent, fmt.Errorf("record notice for loan %d: %w", loan.ID, err)
		}
		sent++
	}
	return sent, nil
}

func dueSoonMessage(loan Loan) Message {
	return Message{
		To:      loan.MemberEmail,
		Subject: "Due soon: " + loan.Title,
		Body: fmt.Sprintf("Dear %s,\n\n%q is due on %s.\n\nYour library\n",
			loan.MemberName, loan.Title, loan.DueOn.Format("Monday, 2 January")),
	}
}

func startOfDay(t time.Time) time.Time {
	y, m, d := t.Date()
	return time.Date(y, m, d, 0, 0, 0, 0, t.Location())
}
