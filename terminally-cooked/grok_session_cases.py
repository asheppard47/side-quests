"""Synthetic Grok regressions collected by test_grade_session.py."""
import json
import tempfile
from pathlib import Path

import grade_session as gs
from grade_session import analyze, pick_buffs, render_html, score


def _grok_fixture(directory, events, summary=None):
    d = Path(directory)
    (d / "summary.json").write_text(json.dumps(summary or {}))
    (d / "events.jsonl").write_text("".join(json.dumps(r) + "\n" for r in events))
    return d


def test_grok_permission_rejection_interrupts_only_at_cancelled_turn_end():
    with tempfile.TemporaryDirectory() as directory:
        d = _grok_fixture(directory, [
            {"type": "turn_started"},
            {"type": "tool_completed", "tool_name": "write_file", "tool_call_id": "a",
             "outcome": "permission_rejected"},
            {"type": "turn_ended", "outcome": "cancelled", "cancellation_category": "permission_rejected"},
            {"type": "turn_ended", "outcome": "cancelled", "cancellation_category": "other"},
            {"type": "turn_ended", "outcome": "success", "cancellation_category": "permission_rejected"},
            {"type": "turn_ended", "outcome": "cancelled"},
            {"type": "interjected"},
        ])
        stats = analyze(d)
        assert stats["interruptions"] == 2, stats["interruptions"]
        assert stats["unknown_results"] == 1


def test_grok_native_writes_count_as_edits():
    names = ["write", "search_replace", "write_file"]
    with tempfile.TemporaryDirectory() as directory:
        d = _grok_fixture(directory, [
            {"type": "tool_completed", "tool_name": name, "tool_call_id": str(i), "outcome": "success"}
            for i, name in enumerate(names)
        ])
        stats = analyze(d)
        assert stats["tool_classes"] == {"edit": 3}, stats["tool_classes"]
        assert stats["tools"] == {"write": 1, "search_replace": 1, "write_file": 1}


def test_grok_output_lookup_is_a_read_without_delegation():
    with tempfile.TemporaryDirectory() as directory:
        d = _grok_fixture(directory, [
            {"type": "tool_completed", "tool_name": "get_command_or_subagent_output",
             "tool_call_id": "a", "outcome": "success"},
            {"type": "tool_completed", "tool_name": "unlisted", "tool_call_id": "b"},
        ])
        stats = analyze(d)
        assert stats["tool_classes"] == {"read": 1, "other": 1}, stats["tool_classes"]
        assert stats["tools"] == {"get_command_or_subagent_output": 1, "Other": 1}


def test_grok_card_reads_session_effort_once_without_inventing_turns():
    with tempfile.TemporaryDirectory() as directory:
        d = _grok_fixture(directory, [{"type": "turn_started", "model_id": "grok-4.7"}] * 2,
                          {"reasoning_effort": "high"})
        stats = analyze(d)
        assert gs.card_fields(stats)["efforts"] == "high"
        assert stats["efforts"] == {"high": 1}
        assert stats["models"] == {"grok-4.7": 2} and stats["user_prompts"] == 2
        (d / "summary.json").write_text('{"reasoning_effort":"private-label"}')
        stats = analyze(d)
        assert gs.card_fields(stats)["efforts"] == "other"
        buffs = pick_buffs(stats)
        assert "private-label" not in render_html(stats, buffs, score(stats, buffs))
        for raw in ("{", "[]", "{}", '{"reasoning_effort":{}}'):
            (d / "summary.json").write_text(raw)
            stats = analyze(d)
            assert stats["efforts"] == {} and stats["user_prompts"] == 2


def test_grok_recompute_stamp_covers_summary_effort():
    with tempfile.TemporaryDirectory() as directory:
        d = _grok_fixture(directory, [], {"reasoning_effort": "low"})
        before = analyze(d)["transcript_sha"]
        (d / "summary.json").write_text('{"reasoning_effort":"high"}')
        assert analyze(d)["transcript_sha"] != before
