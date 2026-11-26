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

const claimOverdueSQL = `
WITH claimed AS (
  INSERT INTO notices (loan_id, kind, sent_at)
  SELECT l.id, 'overdue', $3
  FROM loans l
  WHERE l.returned_on IS NULL AND l.due_on < $1
  ON CONFLICT (loan_id, kind) DO UPDATE SET sent_at = EXCLUDED.sent_at
    WHERE notices.sent_at <= $2
  RETURNING loan_id
)
SELECT l.id, m.name, m.email, b.title, l.due_on
FROM claimed c
JOIN loans l ON l.id = c.loan_id
JOIN members m ON m.id = l.member_id
JOIN books b ON b.isbn = l.isbn
ORDER BY l.id`

// ClaimOverdue implements ReminderStore.
func (s *SQLStore) ClaimOverdue(ctx context.Context, asOf, notSince, at time.Time) ([]Loan, error) {
	rows, err := s.DB.QueryContext(ctx, claimOverdueSQL, asOf, notSince, at)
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

const releaseClaimSQL = `
DELETE FROM notices WHERE loan_id = $1 AND kind = 'overdue' AND sent_at = $2`

// ReleaseClaim implements ReminderStore.
func (s *SQLStore) ReleaseClaim(ctx context.Context, loanID int64, at time.Time) error {
	_, err := s.DB.ExecContext(ctx, releaseClaimSQL, loanID, at)
	return err
}
