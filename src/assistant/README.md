# Front-desk assistant

A small tool-using agent that answers members' questions at the front desk and
helps staff with routine tasks. The front end logs the person in and passes a
`Session` (member ID and role); the agent never takes identity or role from the
conversation.

- `tools.py` — the tools and their permissions. `staff_only` tools are refused
  for members by the agent loop. `needs_confirmation` tools are never run by the
  loop; they come back as `pending` and the front end runs them after a person
  confirms.
- `agent.py` — the loop: at most `max_turns` model calls; tool errors go back to
  the model as error results.
- `anthropic_model.py` — adapter for the Anthropic Messages API.

## Evals

`evals/cases.jsonl` holds the behaviour we check against a real model before a
release (`python -m assistant.evals.run`, needs `ANTHROPIC_API_KEY`). Every tool
has at least one case where it should be used and one where it must not be (for
example, a member asking for a staff-only tool). The unit tests check the file's
format only.
