# Submission checklist — Dark Factory

Deadline: **2026-12-21 18:00 CET = 2026-12-22 02:00 KST**. Target: submitted by
2026-12-21 20:00 KST, six hours early.

## Hard requirements (a miss here is a disqualification)

- [ ] **Three or more coding-agent seats** in BAND Desktop, each configured by us
- [ ] Each seat has its own **generic mandate file**, named after the seat, stating harness
      and model — `python -m harness check` shows `gate1-*` green
- [ ] **Room export** shows our own seats addressing each other by `@handle`, with replies in
      both directions — `gate2-two-way` green
- [ ] **Public GitHub repository** containing `mandates/`, `FACTORY.md` and the room export
- [ ] **`stage-1/` builds and serves from a clean container** following `RUN.md`
- [ ] **Video ≤ 5 minutes**, public on YouTube, **including the room recording**
- [ ] **PDF overview** uploaded through the submission form
- [ ] The app code in the submission came **out of the room**, not from a human editor

## Judged (aim, not gate)

- [ ] `FACTORY.md` lets another team stand the same factory up on a different problem
- [ ] Measured time, model spend, findings-per-stage and human-intervention count are filled in
- [ ] At least one finding demonstrably changed code, with the closing message in the room
- [ ] Contract versions exist where behaviour was redefined, with the changed lines named
- [ ] App is coherent, responsive, and clear in the edge states the spec names (25%)

## Before submitting

- [ ] `python -m harness bundle` produced a folder, and its `gate-report.md` is PASS
- [ ] `room/raw/` holds the untouched BAND export, and `room/messages.jsonl` agrees with it
- [ ] Repo is public and the license file is visible on the repository page
- [ ] Video link opens in a private window (not members-only, not unlisted)
- [ ] PDF opens without the fonts we installed locally
- [ ] Form confirmation saved as a screenshot

## Submission form fields (as published)

1. Public repository URL
2. Video URL
3. PDF overview upload
4. Team / entrant details
5. Track chosen (if tracks are published at kickoff)
