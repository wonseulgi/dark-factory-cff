# BAND room export — what to keep and how to shape it

Judges read the room as proof that the seats did the work. Two things matter more than
anything else in the export: a **two-way `@handle` conversation between your own seats**
and a **handoff that visibly changed the work**.

## What to export

1. In BAND Desktop, open the room your band worked in.
2. Export the room transcript (JSON or Markdown from the room menu) into `room/`.
3. Convert it to `room/messages.jsonl`, one message per line:

```json
{"ts": "2026-12-14T18:12:03+01:00", "from": "@planner", "to": ["@builder", "@critic"], "kind": "handoff", "text": "@builder @critic contract v0.1 is open. Builder: answer whether the multi-write path must be all-or-nothing. Critic: name the case you will attempt first."}
{"ts": "2026-12-14T18:19:41+01:00", "from": "@builder", "to": ["@planner"], "kind": "reply", "text": "@planner yes, all-or-nothing is required by R-004; I need the error meaning when only part of the set exists."}
```

Required per line: `ts`, `from`, `to` (array), `text`. Extra fields are kept as-is.

If the export cannot be converted, keep the raw export in `room/raw/` **and** write the
JSONL by hand from it — but never edit the wording of a message. The transcript and the
JSONL must agree.

## What the harness checks

```sh
python -m harness room
```

- every `from` is a seat in `roster.json`
- at least one pair of seats addressed each other by `@handle` **in both directions**

That second check is the one teams fail. A room where every seat reports to a human, and
never to each other, does not show collaboration.

## Make the collaboration visible on purpose

- Every handoff message starts with the `HANDOFF → @seat` block from the mandate.
- When a reviewer's finding changes the code, the closing message names the finding id and
  the diff. That is the "review changed something" evidence the rubric asks for.
- Keep the boring failures in the room too. A run that failed, a contract that was wrong,
  a fix that broke a neighbour — those are what "recovers from bad work" means.
