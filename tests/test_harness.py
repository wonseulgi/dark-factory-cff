"""Tests for the offline gate checks.

Run from the factory root:

    python3 -m unittest discover -s tests -v

These exist so that a green `harness check` means something: the checker must pass the
real mandates and must fail a mandate that leaks task detail.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from harness.core import (  # noqa: E402
    check_mandates,
    check_room,
    check_roster,
    find_handoff_pairs,
    lint_text,
    load_json,
    load_room,
)


class MandateLintTest(unittest.TestCase):
    def setUp(self) -> None:
        self.rules = load_json(ROOT / "mandates" / "rules.json")

    def test_real_mandates_are_generic(self) -> None:
        report = check_mandates(ROOT)
        self.assertTrue(report.ok, [r.detail + " " + r.advice for r in report.results if not r.ok])

    def test_task_specific_mandate_is_rejected(self) -> None:
        bad = (
            "# Mandate — Bad\n- Seat: `@bad`\n- Harness: Claude Code\n- Model: x\n"
            "## Owns\n## Hands off\n## Rejects\n## Evidence\n"
            "Call POST /reservations and keep the booking in `table_id`.\n"
        )
        problems = lint_text(bad, self.rules)
        rules_hit = {p["rule"] for p in problems}
        self.assertIn("forbidden-pattern", rules_hit)
        self.assertIn("forbidden-term", rules_hit)
        details = " ".join(str(p["detail"]) for p in problems)
        self.assertIn("reservation", details)
        self.assertIn("POST", details)

    def test_missing_required_section_is_rejected(self) -> None:
        thin = "- Seat: `@thin`\n- Harness: Claude Code\n- Model: x\n## Owns\n"
        problems = lint_text(thin, self.rules)
        self.assertTrue(any(p["rule"] == "required-section" for p in problems))

    def test_substring_is_not_a_false_positive(self) -> None:
        text = "- Seat: `@ok`\n- Harness: Claude Code\n- Model: x\n## Owns\n## Hands off\n## Rejects\n## Evidence\nThe system stays stable and suitable.\n"
        self.assertEqual(lint_text(text, self.rules), [])


class RosterTest(unittest.TestCase):
    def test_roster_passes(self) -> None:
        self.assertTrue(check_roster(ROOT).ok)

    def test_two_seats_fail_the_count_gate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "mandates").mkdir()
            (root / "mandates" / "planner.md").write_text(
                "- Seat: `@planner`\n- Harness: h\n- Model: m\n", encoding="utf-8"
            )
            roster = {"seats": [{"handle": "@planner", "mandate": "mandates/planner.md",
                                 "harness": "h", "model": "m"}]}
            (root / "roster.json").write_text(json.dumps(roster), encoding="utf-8")
            report = check_roster(root)
            self.assertFalse(report.ok)
            self.assertTrue(any(r.gate == "gate1-seat-count" and not r.ok for r in report.results))


class RoomTest(unittest.TestCase):
    def test_sample_room_has_two_way_traffic(self) -> None:
        messages = load_room(ROOT / "room" / "messages.sample.jsonl")
        roster = load_json(ROOT / "roster.json")
        handles = {s["handle"].lower() for s in roster["seats"]}
        self.assertTrue(find_handoff_pairs(messages, handles))
        self.assertTrue(check_room(ROOT / "room" / "messages.sample.jsonl", ROOT).ok)

    def test_one_way_traffic_does_not_count(self) -> None:
        messages = [
            {"from": "@planner", "to": ["@builder"], "text": "@builder start"},
            {"from": "@builder", "to": ["@critic"], "text": "@critic review"},
        ]
        handles = {"@planner", "@builder", "@critic"}
        self.assertEqual(find_handoff_pairs(messages, handles), [])


if __name__ == "__main__":
    unittest.main()
