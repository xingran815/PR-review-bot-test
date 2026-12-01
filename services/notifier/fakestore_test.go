package notifier

import (
	"context"
	"sort"
	"sync"
	"time"
)

type notice struct {
	loanID int64
	kind   string
	at     time.Time
}

// fakeStore is an in-memory Store for tests.
type fakeStore struct {
	mu      sync.Mutex
	loans   []Loan
	notices []notice
}

func (s *fakeStore) DueBetween(_ context.Context, from, to time.Time) ([]Loan, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	var out []Loan
	for _, l := range s.loans {
		if l.DueOn.Before(from) || !l.DueOn.Before(to) || s.hasNotice(l.ID, "due-soon") {
			continue
		}
		out = append(out, l)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
	return out, nil
}

func (s *fakeStore) MarkNotified(_ context.Context, loanID int64, kind string, at time.Time) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	for i, n := range s.notices {
		if n.loanID == loanID && n.kind == kind {
			s.notices[i].at = at
			return nil
		}
	}
	s.notices = append(s.notices, notice{loanID, kind, at})
	return nil
}

func (s *fakeStore) hasNotice(loanID int64, kind string) bool {
	for _, n := range s.notices {
		if n.loanID == loanID && n.kind == kind {
			return true
		}
	}
	return false
}

func (s *fakeStore) ClaimOverdue(_ context.Context, asOf, notSince, at time.Time) ([]Loan, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	var out []Loan
	for _, l := range s.loans {
		if !l.DueOn.Before(asOf) || s.notifiedSince(l.ID, "overdue", notSince) {
			continue
		}
		s.setNotice(l.ID, "overdue", at)
		out = append(out, l)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].ID < out[j].ID })
	return out, nil
}

func (s *fakeStore) ReleaseClaim(_ context.Context, loanID int64, at time.Time) error {
	s.mu.Lock()
	defer s.mu.Unlock()
	for i, n := range s.notices {
		if n.loanID == loanID && n.kind == "overdue" && n.at.Equal(at) {
			s.notices = append(s.notices[:i], s.notices[i+1:]...)
			return nil
		}
	}
	return nil
}

func (s *fakeStore) setNotice(loanID int64, kind string, at time.Time) {
	for i, n := range s.notices {
		if n.loanID == loanID && n.kind == kind {
			s.notices[i].at = at
			return
		}
	}
	s.notices = append(s.notices, notice{loanID, kind, at})
}

func (s *fakeStore) notifiedSince(loanID int64, kind string, since time.Time) bool {
	for _, n := range s.notices {
		if n.loanID == loanID && n.kind == kind && n.at.After(since) {
			return true
		}
	}
	return false
}

// fakeSender records messages and fails for the addresses in failFor.
type fakeSender struct {
	sent    []Message
	failFor map[string]bool
}

func (f *fakeSender) Send(_ context.Context, msg Message) error {
	if f.failFor[msg.To] {
		return errSendFailed
	}
	f.sent = append(f.sent, msg)
	return nil
}
