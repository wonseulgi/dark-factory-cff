# Demo video — 5 minutes max, room recording required

A video without the BAND room recording is disqualified, so the room segment is not
optional and not a slideshow. Record the screen, not a deck.

Narration is written in English for the judges; the Korean line under each beat is what to
say if you would rather record in Korean and add English subtitles.

**Before you record**

- Room already has a finished run in it (a fresh empty room proves nothing).
- One finding visibly closed, with the fix message next to it.
- `python -m harness check` passing on screen, ready to run.
- The service already running in a terminal from `docker run --network none`.
- Microphone checked; system audio off; notifications off.

---

### 0:00–0:25 — What this is

**On screen:** the BAND room with four seats, one message each visible.

> "This is a software factory: four coding agents in one BAND room. A planner agrees the
> contract, a builder implements it, a critic tries to break it, a fixer repairs what
> breaks. Nobody steers them once the run starts."

*한국어: 네 명의 코딩 에이전트가 BAND 방 하나에서 일하는 소프트웨어 공장입니다. 기획·구현·검증·수리를 각자 맡고, 실행이 시작되면 사람은 개입하지 않습니다.*

### 0:25–1:10 — The contract gate

**On screen:** scroll `contract/` briefly, then the planner's message announcing v0.2.

> "The first thing the planner produces isn't code, it's a contract: requirements with
> identifiers, invariants, and an acceptance list someone else can apply. The builder is
> not allowed to start without it. When the builder found an undefined case, the planner
> published v0.2 and named the two lines that changed — everything after that reviews
> against v0.2, not v0.1."

*한국어: 기획자가 먼저 만드는 건 코드가 아니라 계약입니다. 계약 없이는 구현을 시작할 수 없고, 정의되지 않은 동작이 나오면 계약을 새 버전으로 올립니다.*

### 1:10–2:10 — Room recording: the seats talking to each other

**On screen:** the room, unedited playback. Point at the `@handle` in each message.

> "This is the room as it ran. The planner addresses the builder and the critic together;
> the builder answers with the one question that blocks it; the critic names the case it
> will attempt before it reads the code. Every handoff uses the same block: state, ask,
> evidence. That is what makes the next seat able to act without asking a human."

*한국어: 편집하지 않은 room 녹화입니다. 서로를 @handle로 호명하고, 상태·요청·증거 형식으로 넘깁니다.*

### 2:10–3:05 — A finding that changed the work

**On screen:** `review/findings.md` F-001, then `fixes/F-001.md`, then the critic's closing
message.

> "The critic filed F-001: repeating an identical write returned success but created a
> second record. Expected, actual, and three commands to reproduce. The fixer reproduced
> it, changed one file, and re-ran both the original reproduction and the previous
> finding's — because fixes break neighbours. The critic closed it. The change in the code
> is traceable to the finding, and the finding is traceable to a requirement."

*한국어: 검증자가 결함을 접수하고, 수리자가 재현→최소 수정→회귀 재확인까지 남깁니다. 통과는 주장이 아니라 명령 출력으로 증명됩니다.*

### 3:05–3:45 — The app the factory built

**On screen:** the running service, real requests, then the container starting with
`--network none`.

> "This is what the factory produced — running here from a clean container with the network
> switched off, following `RUN.md` alone. If it didn't start, it would score zero, so this
> is the check we run every time before we push."

*한국어: 네트워크를 끈 클린 컨테이너에서 실행되는 결과물입니다. 여기서 뜨지 않으면 0점이기 때문에 매번 확인합니다.*

### 3:45–4:30 — Evidence a judge can re-run

**On screen:** terminal — `python -m harness check` printing PASS, then the gate table.

> "Before every push, one command checks the gates that can be checked offline: three or
> more seats with matching mandates, two-way traffic in the room, a container that has the
> files it needs, and mandates that stayed generic. Then it bundles the factory, the room,
> the findings and the fixes into one folder."

*한국어: push 전에 게이트를 자동 점검하고, 심사위원이 재현할 수 있는 증거 묶음을 만듭니다.*

### 4:30–5:00 — What it cost, and close

**On screen:** the cost table in `FACTORY.md`.

> "Four seats, one shared room, zero human messages during the run. The expensive seat was
> the critic, and it was worth it: most of the progress came from findings, not from the
> first draft. Point the planner at a different spec and the same factory runs."

*한국어: 가장 값비싼 좌석은 검증자였고, 진전의 대부분은 첫 구현이 아니라 결함에서 나왔습니다.*

---

## Upload

YouTube, public, title: `Contract-First Factory — Dark Factory Hackathon 2026`.
Description: repository link, seat table, and one line on what was reused. Do not use
third-party music.
