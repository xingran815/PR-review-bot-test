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
	// WithTx runs fn in a transaction, committing if fn returns nil.
	WithTx(ctx context.Context, fn func(Tx) error) error
}

// Tx is a database transaction. See Store.WithTx.
type Tx interface {
	// OverdueForUpdate returns open loans due before asOf without an "overdue"
	// notice sent after notSince, and locks them until the transaction ends;
	// loans locked by another transaction are skipped.
	OverdueForUpdate(ctx context.Context, asOf, notSince time.Time) ([]Loan, error)
	// MarkNotified records that a notice of the given kind was sent for a loan.
	MarkNotified(ctx context.Context, loanID int64, kind string, at time.Time) error
}
