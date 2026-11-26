package notifier

import (
	"context"
	"time"
)

// Loan is an open loan joined with what an e-mail needs about it.
type Loan struct {
	ID          int64
	MemberName  string
	MemberEmail string
	Title       string
	DueOn       time.Time
}

// Store is the notifier's view of the library database.
type Store interface {
	// DueBetween returns open loans due in [from, to) without a "due-soon" notice.
	DueBetween(ctx context.Context, from, to time.Time) ([]Loan, error)
	// MarkNotified records that a notice of the given kind was sent for a loan.
	MarkNotified(ctx context.Context, loanID int64, kind string, at time.Time) error
}

// ClaimOverdue atomically records an "overdue" notice at `at` for every open
// loan due before asOf that has no such notice sent after notSince, and
// returns those loans. Concurrent callers never get the same loan.
// ReleaseClaim undoes a claim whose e-mail could not be sent.
type ReminderStore interface {
	ClaimOverdue(ctx context.Context, asOf, notSince, at time.Time) ([]Loan, error)
	ReleaseClaim(ctx context.Context, loanID int64, at time.Time) error
}
