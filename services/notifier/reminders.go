package notifier

import (
	"context"
	"fmt"
	"log/slog"
	"time"
)

// ReminderEveryDays is the minimum number of days between two reminders for
// the same loan.
const ReminderEveryDays = 7

// SendOverdueReminders e-mails a reminder for every overdue loan that has not
// had one in the last ReminderEveryDays days, and returns how many it sent.
// Loans are claimed in one statement before any e-mail is sent, so several
// notifier instances can run at the same time without reminding a loan twice,
// and no database lock is held while talking to the mail service.
func SendOverdueReminders(ctx context.Context, store ReminderStore, sender Sender, now time.Time) (int, error) {
	notSince := now.AddDate(0, 0, -ReminderEveryDays)
	loans, err := store.ClaimOverdue(ctx, startOfDay(now), notSince, now)
	if err != nil {
		return 0, fmt.Errorf("claim overdue loans: %w", err)
	}
	sent := 0
	for _, loan := range loans {
		if err := sender.Send(ctx, overdueMessage(loan)); err != nil {
			slog.WarnContext(ctx, "overdue reminder failed", "loan", loan.ID, "err", err)
			if err := store.ReleaseClaim(ctx, loan.ID, now); err != nil {
				return sent, fmt.Errorf("release claim for loan %d: %w", loan.ID, err)
			}
			continue
		}
		sent++
	}
	return sent, nil
}

func overdueMessage(loan Loan) Message {
	return Message{
		To:      loan.MemberEmail,
		Subject: "Overdue: " + loan.Title,
		Body: fmt.Sprintf("Dear %s,\n\n%q was due on %s. Please bring it back.\n\nYour library\n",
			loan.MemberName, loan.Title, loan.DueOn.Format("2 January")),
	}
}
