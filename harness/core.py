"""Offline gate checks for the Dark Factory submission.

Run from the factory root:

    python -m harness check          # gates 1, 2 and the mandate half of gate 4
    python -m harness lint           # mandate genericity, human-readable
    python -m harness room           # room log shape only
    python -m harness smoke          # start the scaffold service and hit /health
    python -m harness bundle         # build an evidence folder for the judges

Nothing here needs network access, a model, or BAND. It is the check you run before
you push, so that a gate never fails for a reason you could have caught locally.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import time
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES_PATH = ROOT / "mandates" / "rules.json"
ROSTER_PATH = ROOT / "roster.json"
DEFAULT_ROOM = ROOT / "room" / "messages.jsonl"


@dataclass
class Result:
    gate: str
    ok: bool
    detail: str = ""
    advice: str = ""


@dataclass
class Report:
    results: list[Result] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return all(r.ok for r in self.results)

    def add(self, gate: str, ok: bool, detail: str = "", advice: str = "") -> None:
        self.results.append(Result(gate, ok, detail, advice))


# --------------------------------------------------------------------------- helpers


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def load_room(path: Path) -> list[dict]:
    """One JSON object per line, as exported from the BAND room."""
    messages: list[dict] = []
    if not path.exists():
        return messages
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            messages.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{line_no}: not JSON ({exc})") from exc
    return messages


# ------------------------------------------------------------------- gate 1: roster


def check_roster(root: Path = ROOT) -> Report:
    report = Report()
    roster_path = root / "roster.json"
    if not roster_path.exists():
        report.add("gate1-roster", False, "roster.json is missing")
        return report
    roster = load_json(roster_path)
    seats = roster.get("seats") or []
    handles = [str(s.get("handle", "")).strip() for s in seats]
    distinct = {h.lower() for h in handles if h}

    report.add(
        "gate1-seat-count",
        len(distinct) >= 3,
        f"{len(distinct)} distinct seat(s) configured, 3 required",
        "Add coding-agent seats in BAND Desktop and list each one in roster.json.",
    )

    for seat in seats:
        handle = str(seat.get("handle", "")).strip()
        mandate = str(seat.get("mandate", "")).strip()
        harness = str(seat.get("harness", "")).strip()
        model = str(seat.get("model", "")).strip()
        label = handle or "(seat without handle)"

        if not handle.startswith("@"):
            report.add("gate1-handle", False, f"{label}: handle must start with @")
        if not mandate:
            report.add("gate1-mandate", False, f"{label}: no mandate path")
            continue

        path = (root / mandate).resolve()
        if not path.exists():
            report.add("gate1-mandate", False, f"{label}: {mandate} does not exist")
            continue
        expected_stem = handle.lstrip("@").lower()
        report.add(
            "gate1-mandate-named",
            path.stem.lower() == expected_stem,
            f"{label}: mandate file is {path.name}",
            "The mandate file is named after the seat it belongs to.",
        )
        text = path.read_text(encoding="utf-8").lower()
        report.add(
            "gate1-mandate-declares-run",
            bool(harness) and harness.lower() in text and bool(model) and model.lower() in text,
            f"{label}: mandate {'names' if harness and model else 'does not name'} harness and model",
            "Each mandate states which harness and which model the seat runs.",
        )
    return report


# ------------------------------------------------------- gate 4: mandate genericity


def lint_text(text: str, rules: dict) -> list[dict]:
    """Return one dict per problem found in a mandate body."""
    problems: list[dict] = []
    low = text.lower()

    for marker in rules.get("required_markers", []):
        if marker.lower() not in low:
            problems.append({"rule": "required-section", "detail": marker, "line": None})

    for term in rules.get("forbidden_terms", []):
        # Word-ish boundaries (a trailing plural s allowed), so that "table" does not
        # fire on "stable" or "suitable".
        pattern = r"(?<![a-z])" + re.escape(term) + r"s?(?![a-z])"
        for match in re.finditer(pattern, low):
            line = low.count("\n", 0, match.start()) + 1
            problems.append(
                {"rule": "forbidden-term", "detail": term, "line": line}
            )

    for spec in rules.get("forbidden_patterns", []):
        for match in re.finditer(spec["pattern"], text):
            line = text.count("\n", 0, match.start()) + 1
            problems.append(
                {
                    "rule": "forbidden-pattern",
                    "detail": f"{match.group(0)!r} looks like {spec['why']}",
                    "line": line,
                }
            )
    return problems


def check_mandates(root: Path = ROOT) -> Report:
    report = Report()
    rules = load_json(root / "mandates" / "rules.json")
    for path in sorted((root / "mandates").glob("*.md")):
        problems = lint_text(path.read_text(encoding="utf-8"), rules)
        report.add(
            "gate4-mandate-generic",
            not problems,
            f"{path.name}: {len(problems)} issue(s)",
            "; ".join(
                f"L{p['line']} {p['rule']}: {p['detail']}" if p["line"] else f"{p['rule']}: {p['detail']}"
                for p in problems[:6]
            ),
        )
    return report


# ---------------------------------------------------------- gate 2: room evidence


def find_handoff_pairs(messages: list[dict], handles: set[str]) -> list[tuple[str, str]]:
    """Pairs (a, b) where a addressed b by @handle and b addressed a back."""
    pairs: list[tuple[str, str]] = []
    senders = {m.get("from", "").strip().lower() for m in messages}
    for a in sorted(handles):
        for b in sorted(handles):
            if a == b:
                continue
            a_to_b = any(
                m.get("from", "").strip().lower() == a and f"@{b.lstrip('@')}" in str(m.get("text", "")).lower()
                for m in messages
            )
            b_to_a = any(
                m.get("from", "").strip().lower() == b and f"@{a.lstrip('@')}" in str(m.get("text", "")).lower()
                for m in messages
            )
            if a_to_b and b_to_a and a in senders and b in senders:
                pairs.append((a, b))
    return pairs


def check_room(path: Path = DEFAULT_ROOM, root: Path = ROOT) -> Report:
    report = Report()
    try:
        messages = load_room(path)
    except ValueError as exc:
        report.add("gate2-room-log", False, str(exc))
        return report

    if not messages:
        report.add(
            "gate2-room-log",
            False,
            f"no messages at {path}",
            "Export the BAND room as JSONL (one message per line) and drop it here.",
        )
        return report

    roster = load_json(root / "roster.json") if (root / "roster.json").exists() else {}
    handles = {
        str(s.get("handle", "")).strip().lower()
        for s in roster.get("seats", [])
        if str(s.get("handle", "")).strip()
    }
    unknown = sorted(
        {str(m.get("from", "")).strip().lower() for m in messages} - handles
    )

    report.add(
        "gate2-room-log",
        True,
        f"{len(messages)} message(s) from {len({m.get('from') for m in messages})} sender(s)",
    )
    report.add(
        "gate2-known-senders",
        not unknown,
        f"unrecognised sender(s): {', '.join(unknown)}" if unknown else "every sender is a configured seat",
        "A message from outside your roster does not count as seat collaboration.",
    )
    pairs = find_handoff_pairs(messages, handles)
    report.add(
        "gate2-two-way",
        bool(pairs),
        f"{len(pairs)} two-way @handle exchange(s): "
        + (", ".join(f"{a}↔{b}" for a, b in pairs[:4]) if pairs else "none found"),
        "At least one pair of your own seats must address each other and reply in both directions.",
    )
    return report


# ------------------------------------------------------------- gate 3: container


def check_container(root: Path = ROOT) -> Report:
    report = Report()
    service = root / "scaffold" / "service"
    for name, why in (("Dockerfile", "a clean container needs a build file"), ("RUN.md", "judges follow RUN.md")):
        report.add(
            "gate3-container-file",
            (service / name).exists(),
            f"{service.name}/{name} {'present' if (service / name).exists() else 'missing'}",
            why,
        )
    return report


# ------------------------------------------------------------------- extras


def smoke(root: Path = ROOT, port: int = 8710) -> Report:
    """Start the scaffold service with no network access needed and read /health."""
    report = Report()
    script = root / "scaffold" / "service" / "app.py"
    if not script.exists():
        report.add("smoke", False, "scaffold/service/app.py missing")
        return report
    proc = subprocess.Popen(
        [sys.executable, str(script), "--port", str(port)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        deadline = time.time() + 10
        body = ""
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as resp:
                    body = resp.read().decode()
                    break
            except Exception:
                time.sleep(0.2)
        ok = '"ok"' in body or "'ok'" in body or "ok" == body.strip()
        report.add("smoke", ok, body.strip()[:120] or "no response from /health")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
    return report


def bundle(root: Path = ROOT, outdir: Path | None = None) -> Path:
    """Copy the evidence a judge needs into one folder, then report gate status."""
    stamp = time.strftime("%Y%m%d-%H%M")
    outdir = outdir or root / "dist" / f"evidence-{stamp}"
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)

    for rel in ("FACTORY.md", "roster.json", "README.md", "PLAN.md", "DEMO_SCRIPT.md", "SUBMISSION.md"):
        src = root / rel
        if src.exists():
            shutil.copy2(src, outdir / rel)
    for folder in ("mandates", "room", "contract", "review", "fixes", "traces"):
        src = root / folder
        if src.exists():
            shutil.copytree(src, outdir / folder, dirs_exist_ok=True)

    report = Report()
    for part in (check_roster(root), check_room(root=root), check_mandates(root), check_container(root)):
        report.results.extend(part.results)
    (outdir / "gate-report.md").write_text(render(report), encoding="utf-8")
    return outdir


def render(report: Report) -> str:
    lines = ["# Gate report", "", f"Overall: {'PASS' if report.ok else 'FAIL'}", ""]
    lines.append("| gate | result | detail |")
    lines.append("|---|---|---|")
    for r in report.results:
        lines.append(f"| {r.gate} | {'ok' if r.ok else '**fail**'} | {r.detail} |")
    advice = [r for r in report.results if not r.ok and r.advice]
    if advice:
        lines += ["", "## What to do"]
        for r in advice:
            lines.append(f"- **{r.gate}** — {r.advice}")
    return "\n".join(lines) + "\n"
