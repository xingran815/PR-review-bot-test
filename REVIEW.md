---
test_image: golang:1.26-trixie
test_setup: sh scripts/setup-tests.sh
test: sh scripts/test-all.sh
lint: sh scripts/lint-all.sh
test_network: false
test_timeout_min: 15
sensitive_paths: [src/shelf/storage.py, src/assistant/tools.py]
staging_domains: ["*.staging.shelf.example"]
staging_paths: [/health, /version]
---
# Review rules

- Amounts of money are integers in cents.
- Use the library's clock (`Library.today`) instead of calling `date.today()` directly.
- New public functions, API routes and assistant tools need tests.
- `src/shelf/exporter.py` is a stop-gap script until the reporting service
  exists; only report problems that make it crash.
