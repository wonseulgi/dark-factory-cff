# FACTORY.md — Contract-First Factory (CFF)

A band of four coding-agent seats that will take any written specification, agree a
contract, build against it, try to break each other's work, and repair what breaks —
without a human steering during the run.

This file is the operating manual. Together with `mandates/` it should be enough for
another team to stand the factory up on a different problem, which is the standard the
event's rubric sets for the Factory score.

---

## 1. The idea in one paragraph

Most multi-agent demos pass a task down a line: plan, build, done. The review step is
decorative, so the room shows cooperation but not consequence. CFF makes **rejection
load-bearing**: nothing is "done" without a contract that says what done means, a critic
whose findings carry reproductions, and a fixer who must show the reproduction passing
*and* prove no neighbour regressed. Every one of those steps leaves a file and a room
message, which is what a judge needs in order to believe the seats, not the human, did
the work.

## 2. Seats

| Handle | Owns | Writes | Never |
|---|---|---|---|
| `@planner` | contract, stage plan, contract decisions | `contract/` | product code |
| `@builder` | implementation, build instructions, automated checks | the service folder | redefines the contract |
| `@critic` | adversarial verification, findings, verdicts | `review/` | fixes code |
| `@fixer` | closing findings, regression re-checks | `fixes/` | makes product decisions |

Every mandate is generic by design: it describes **how a seat works**, never what this
edition's task is. `python -m harness lint` enforces that mechanically.

Optional fifth seat, if the room feels thin: `@scribe` — keeps `BUILD_LOG.md` and exports
the room at every handoff. It has no write access to code.

## 3. The loop

```
spec ─▶ planner: contract v0.x + stage plan
          │  (announced to every seat in one message)
          ▼
       builder: implement one requirement at a time, with a check per requirement
          │
          ▼
       critic: attempt to break each requirement, file F-### with a reproduction
          │
          ▼
       fixer: reproduce → smallest change → re-run original + previous finding
          │
          ▼
       critic: re-run, close or reopen
          │
          └─▶ planner: contract decision if behaviour was undefined
```

Three rules keep the loop honest:

1. **No contract, no code.** A builder that starts before a contract exists has to stop.
2. **No reproduction, no finding.** A worry without a reproduction goes to
   `review/concerns.md`, not to the fix queue.
3. **No self-closing.** The seat that filed a finding is the only seat that closes it.

## 4. Standing it up in BAND Desktop

1. Create four coding-agent seats. Name them exactly `planner`, `builder`, `critic`,
   `fixer` so the handles match `roster.json`.
2. Point each seat's instructions at its mandate file (`mandates/<seat>.md`), and set the
   harness and model the seat actually runs. Update `roster.json` to match — the gate
   check compares them.
3. Create one room and put all four seats in it. The room is the evidence, so nothing
   important happens in a private DM.
4. Give `@planner` the written specification, alone, as the first message. Do not explain
   the task to the other seats; that is the planner's job, and the handoff is part of what
   is being judged.
5. Once the run starts, do not speak in the room. If you must intervene, do it in a
   separate channel so the room stays a record of the factory working alone.

## 5. What is measured, and what it cost

Fill this in during the run; the rubric asks for measured time and spend rather than
impressions.

| Measure | How to get it | Value |
|---|---|---|
| Wall-clock per stage | first builder message → stage's acceptance run | |
| Model calls / tokens per stage | BAND seat usage, summed per seat | |
| Findings per stage, and how many changed code | `review/findings.md` | |
| Rework rate | fixes that touched more than one file | |
| Human interventions | messages from a human in the room (target: 0) | |
| Container start time | `time docker run --network none …` | |

## 6. How the factory catches and recovers from bad work

- **Contract drift** — a builder that changes behaviour the contract calls stable is
  caught by the critic reading the contract first, not the code.
- **Test-shaped code** — the critic's cases are chosen from the contract, so passing the
  shipped checks is not enough to get a `pass` verdict.
- **Regressions from fixes** — the fixer re-runs the previous finding's reproduction before
  asking for a close.
- **A dead seat** — the planner reissues the handoff and, if the seat does not answer in
  one turn, takes the smallest possible step itself and records the deviation in
  `contract/decisions.md`. The run continues; the deviation is visible.
- **An unusable contract** — the builder is allowed to reject it once, with the specific
  question that blocks work. A second rejection escalates to the planner's decision log.

## 7. Limitations, stated plainly

- Mandates cannot contain task detail, so the planner carries the entire task context. If
  the planner misreads the specification, the whole run misreads it. The contract gate is
  the mitigation, not a cure.
- The factory is tuned for specification-driven work with observable behaviour. For
  open-ended product design the critic has little to grip.
- Cost scales with findings, not with code size: an adversarial critic is the expensive
  seat and the one worth paying for.

## 8. Reusing it on another problem

Point `@planner` at a different specification. Change nothing else. The contract, finding
and fix artifacts are task-neutral, and `harness lint` will fail the build if a mandate
has quietly absorbed a detail from this edition.
