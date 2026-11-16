// Command notifier sends the daily library e-mails.
package main

import (
	"context"
	"database/sql"
	"flag"
	"log/slog"
	"os"
	"os/signal"
	"syscall"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"

	"github.com/xingran815/PR-review-bot-test/services/notifier"
)

func main() {
	os.Exit(run())
}

func run() int {
	dsn := flag.String("dsn", os.Getenv("NOTIFIER_DSN"), "PostgreSQL connection string")
	mailURL := flag.String("mail-url", os.Getenv("MAIL_URL"), "mail service base URL")
	flag.Parse()
	if *dsn == "" || *mailURL == "" {
		slog.Error("-dsn and -mail-url are required")
		return 2
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	db, err := sql.Open("pgx", *dsn)
	if err != nil {
		slog.Error("open database", "err", err)
		return 1
	}
	defer db.Close()

	store := &notifier.SQLStore{DB: db}
	mailer := notifier.NewMailer(*mailURL, os.Getenv("MAIL_TOKEN"))
	sent, err := notifier.SendDueSoon(ctx, store, mailer, time.Now())
	if err != nil {
		slog.Error("due-soon digest", "err", err, "sent", sent)
		return 1
	}
	slog.Info("due-soon digest done", "sent", sent)

	reminded, err := notifier.SendOverdueReminders(ctx, store, mailer, time.Now())
	if err != nil {
		slog.Error("overdue reminders", "err", err, "sent", reminded)
		return 1
	}
	slog.Info("overdue reminders done", "sent", reminded)
	return 0
}
