#!/bin/sh
# Installs the test and lint tools into the repository folder: the review bot
# keeps only that folder between steps. Runs with network; tests and lint
# (scripts/test-all.sh, scripts/lint-all.sh) run without.
# Image: golang:1.26-trixie (Go, Python 3, g++). CMake and Open MPI come from PyPI.
set -eu
export GOPATH="$HOME/go" GOFLAGS=-mod=readonly

python3 -m venv --without-pip .venv
curl -fsSL https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py
.venv/bin/python /tmp/get-pip.py -q
.venv/bin/pip install -q pytest==9.2.0 pytest-cov==7.1.0 ruff==0.17.6 cmake==4.5.1 openmpi==5.0.11

(cd services/notifier && go mod download)
