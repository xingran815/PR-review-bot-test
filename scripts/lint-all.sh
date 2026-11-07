#!/bin/sh
# Formatting and lint checks, after scripts/setup-tests.sh. Prints one
# problem per line as path:line[:col]: message.
export PATH="$PWD/.venv/bin:$PATH"
export GOPATH="$HOME/go" GOFLAGS=-mod=readonly
status=0

ruff check --output-format=concise --no-fix --quiet . || status=1
ruff format --check --output-format=concise --quiet . || status=1

unformatted=$(cd services/notifier && gofmt -l .)
for f in $unformatted; do
  echo "services/notifier/$f:1: would be reformatted by gofmt"
  status=1
done
vet=$(cd services/notifier && go vet ./... 2>&1)
if [ -n "$vet" ]; then
  echo "$vet" | sed -n 's|^\./|services/notifier/|p'
  status=1
fi

exit $status
