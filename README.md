# Dark Factory — Contract-First Factory

Submission for the **Dark Factory Hackathon** (Starfield Labs × BAND, 14–21 December 2026).

A band of **four coding-agent seats** in BAND Desktop — `@planner`, `@builder`, `@critic`,
`@fixer` — that agree a contract before any code is written, build against it, try to break
each other's work, and repair what breaks, with no human in the room during the run.

The interesting part is not that agents can write code. It is that **rejection has
consequences**: a reviewer's finding is only closed when a reproduction passes *and* the
previous fix still holds. Each of those steps leaves a file and a room message, so the
evidence is auditable rather than asserted.

## Repository map

| Path | What it is |
|---|---|
| `PLAN.md` | Strategy, schedule, risks, and what the event's rules demand |
| `FACTORY.md` | How the factory works and how to stand it up — the document judges reuse |
| `mandates/` | One generic mandate per seat (role, handoff, rejection, evidence) |
| `roster.json` | Seat → handle → harness → model → mandate file |
| `harness/` | Offline checks: gates, mandate genericity, room evidence, evidence bundle |
| `room/` | Room export format, and a sample of the conversation shape judges look for |
| `scaffold/service/` | A toy service for rehearsing the loop (not the submitted app) |
| `DEMO_SCRIPT.md` | Five-minute video script, including the room-recording segment |
| `SUBMISSION.md` | The submission checklist, item by item |

## Quickstart

Requires Python 3.11+. No dependencies, no network.

```sh
python -m harness check                  # the four gates, as far as they can be checked offline
python -m harness lint                   # mandate genericity only
python -m harness room --room room/messages.sample.jsonl
python -m harness smoke                  # start the toy service and read /health
python3 -m unittest discover -s tests    # tests for the checker itself
```

`harness check` exits non-zero on a failed gate, so it can run in CI or in a pre-push hook.

```sh
python -m harness bundle                 # dist/evidence-<timestamp>/ with FACTORY.md, mandates,
                                         # room, contract, review, fixes and a gate report
```

## The toy service

`scaffold/service` is a deliberately incomplete HTTP service with a `/health` endpoint and
a `RUN.md` that works from a clean container with no network:

```sh
cd scaffold/service
docker build -t df-service:latest .
docker run --rm --network none -p 8080:8080 df-service:latest
curl -s http://127.0.0.1:8080/health
```

It exists so seats can practise the start/health/modify loop. **Code a human writes by
hand does not count as a stage** under the event rules; the submitted service is built by
the band inside the room, and the room log is what shows it.

## Why the mandates are generic

The event disqualifies a mandate that names anything specific to the set task — a route, a
field, an error code. CFF treats that rule as a design constraint rather than paperwork:
the mandates describe only how a seat works, so the same four files can be pointed at a
different specification without edits. `harness lint` fails the build if a mandate ever
absorbs a detail from this edition.

## License

Apache License 2.0 — see `LICENSE`.
