# shelf

A small lending system for a public library.

| Part | Language | What it does |
|---|---|---|
| `src/shelf/` | Python | Lending core: catalog, members, loans, JSON storage, read-only HTTP API (WSGI) |
| `src/assistant/` | Python | Front-desk assistant: a tool-using agent over the lending core ([README](src/assistant/README.md)) |
| `services/notifier/` | Go | Daily e-mails to members, from the central PostgreSQL database (`schema.sql`) |
| `recsys/` | C++ / MPI | "Similar books" embeddings, trained and scored on several ranks |

## Lending rules

- A loan lasts 14 days. A member can have at most 3 books at a time.
- A loan is overdue once its due date has passed.
- Search the catalog by title or author with `Catalog.search(text)`; matching ignores case.
- Library state is saved to and loaded from one JSON file (`shelf.storage`).

## HTTP API

All routes are `GET` and return JSON.

| Route | Returns |
|---|---|
| `/health` | `{"status": "ok"}` |
| `/version` | `{"version": "…"}` |
| `/books?q=…` | books (all, or those matching `q`) with `available` copies |
| `/members/<member_id>/loans` | the member's open loans; 404 for an unknown member |
| `/members/<member_id>/fees` | `{"member_id": …, "fees_cents": …}`: the member's late fees as of today |

## Development

```sh
pip install -e '.[dev]'
pytest
ruff check . && ruff format --check .
(cd services/notifier && go test ./...)
cmake -S recsys -B build && cmake --build build && ctest --test-dir build
```

Everything at once, as the review bot runs it (see `REVIEW.md`), in a
`golang:1.26-trixie` container with the repository as the working folder:

```sh
sh scripts/setup-tests.sh   # needs network
sh scripts/test-all.sh
sh scripts/lint-all.sh
```
