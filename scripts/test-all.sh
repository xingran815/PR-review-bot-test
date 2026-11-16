#!/bin/sh
# Runs every test suite in the repository, after scripts/setup-tests.sh.
set -eu
export PATH="$PWD/.venv/bin:$PATH"
export GOPATH="$HOME/go" GOFLAGS=-mod=readonly
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
export COVERAGE_FILE=/tmp/.coverage

echo "== python"
pytest -q -p no:cacheprovider --cov=shelf --cov=assistant --cov-report=term-missing

echo "== go"
(cd services/notifier && go test ./...)

echo "== c++"
cmake -S recsys -B /tmp/recsys-build -DCMAKE_BUILD_TYPE=Release >/dev/null
cmake --build /tmp/recsys-build -j 2
ctest --test-dir /tmp/recsys-build --output-on-failure
