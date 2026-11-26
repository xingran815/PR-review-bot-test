package notifier

import (
	"context"
	"errors"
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
	var errs []error
	for i, loan := range loans {
		if ctx.Err() != nil {
			for _, rest := range loans[i:] {
				errs = append(errs, releaseClaim(store, rest.ID, now))
			}
			errs = append(errs, ctx.Err())
			break
		}
		if err := sender.Send(ctx, overdueMessage(loan)); err != nil {
			slog.WarnContext(ctx, "overdue reminder failed", "loan", loan.ID, "err", err)
			errs = append(errs, releaseClaim(store, loan.ID, now))
			continue
		}
		sent++
	}
	return sent, errors.Join(errs...)
}

// releaseClaim gives a claimed loan back so the next run retries it. It uses
// its own context, so a cancelled run still releases what it did not send.
func releaseClaim(store ReminderStore, loanID int64, now time.Time) error {
	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := store.ReleaseClaim(ctx, loanID, now); err != nil {
		return fmt.Errorf("release claim for loan %d: %w", loanID, err)
	}
	return nil
}

func overdueMessage(loan Loan) Message {
	return Message{
		To:      loan.MemberEmail,
		Subject: "Overdue: " + loan.Title,
		Body: fmt.Sprintf("Dear %s,\n\n%q was due on %s. Please bring it back.\n\nYour library\n",
			loan.MemberName, loan.Title, loan.DueOn.Format("2 January")),
	}
}
