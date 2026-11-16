package notifier

import (
	"context"
	"database/sql"
	"time"
)

// SQLStore implements Store on the library's PostgreSQL database (schema.sql).
type SQLStore struct {
	DB *sql.DB
}

const dueBetweenSQL = `
SELECT l.id, m.name, m.email, b.title, l.due_on
FROM loans l
JOIN members m ON m.id = l.member_id
JOIN books b ON b.isbn = l.isbn
WHERE l.returned_on IS NULL
  AND l.due_on >= $1 AND l.due_on < $2
  AND NOT EXISTS (
    SELECT 1 FROM notices n WHERE n.loan_id = l.id AND n.kind = 'due-soon'
  )
ORDER BY l.id`

// DueBetween implements Store.
func (s *SQLStore) DueBetween(ctx context.Context, from, to time.Time) ([]Loan, error) {
	rows, err := s.DB.QueryContext(ctx, dueBetweenSQL, from, to)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var loans []Loan
	for rows.Next() {
		var l Loan
		if err := rows.Scan(&l.ID, &l.MemberName, &l.MemberEmail, &l.Title, &l.DueOn); err != nil {
			return nil, err
		}
		loans = append(loans, l)
	}
	return loans, rows.Err()
}

const markNotifiedSQL = `
INSERT INTO notices (loan_id, kind, sent_at) VALUES ($1, $2, $3)
ON CONFLICT (loan_id, kind) DO UPDATE SET sent_at = EXCLUDED.sent_at`

// MarkNotified implements Store.
func (s *SQLStore) MarkNotified(ctx context.Context, loanID int64, kind string, at time.Time) error {
	_, err := s.DB.ExecContext(ctx, markNotifiedSQL, loanID, kind, at)
	return err
}

// WithTx implements Store.
func (s *SQLStore) WithTx(ctx context.Context, fn func(Tx) error) error {
	tx, err := s.DB.BeginTx(ctx, nil)
	if err != nil {
		return err
	}
	if err := fn(sqlTx{tx}); err != nil {
		_ = tx.Rollback()
		return err
	}
	return tx.Commit()
}

type sqlTx struct {
	tx *sql.Tx
}

const overdueForUpdateSQL = `
SELECT l.id, m.name, m.email, b.title, l.due_on
FROM loans l
JOIN members m ON m.id = l.member_id
JOIN books b ON b.isbn = l.isbn
WHERE l.returned_on IS NULL
  AND l.due_on < $1
  AND NOT EXISTS (
    SELECT 1 FROM notices n
    WHERE n.loan_id = l.id AND n.kind = 'overdue' AND n.sent_at > $2
  )
ORDER BY l.id
FOR UPDATE OF l SKIP LOCKED`

func (t sqlTx) OverdueForUpdate(ctx context.Context, asOf, notSince time.Time) ([]Loan, error) {
	rows, err := t.tx.QueryContext(ctx, overdueForUpdateSQL, asOf, notSince)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	var loans []Loan
	for rows.Next() {
		var l Loan
		if err := rows.Scan(&l.ID, &l.MemberName, &l.MemberEmail, &l.Title, &l.DueOn); err != nil {
			return nil, err
		}
		loans = append(loans, l)
	}
	return loans, rows.Err()
}

func (t sqlTx) MarkNotified(ctx context.Context, loanID int64, kind string, at time.Time) error {
	_, err := t.tx.ExecContext(ctx, markNotifiedSQL, loanID, kind, at)
	return err
}
