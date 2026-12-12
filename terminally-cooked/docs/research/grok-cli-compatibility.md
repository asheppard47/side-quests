---
schema_version: 2
title: "Grok CLI compatibility"
doc_type: research
created: "2026-12-11"
last_audit: "2026-12-11"
audit_status: current
domain: docs
parent: terminally-cooked/docs/research/INDEX.md
triggers: ["Grok CLI compatibility", "Grok session events"]
---
# Grok CLI compatibility

| Local CLI check | Recorded format |
|---|---|
| 19 Nov 2026 · 1.0.78 and 1.0.84 | Permission cancellations, `write` and `search_replace` |
| 2 Dec 2026 · 1.0.97 and 1.0.98 | Same `~/.grok/sessions/<cwd>/<uuid>/` store for interactive and headless runs (`-p`, `--prompt-file`, `--output-format json`). `grok export` produces Markdown only and `grok trace` produces a tar.gz archive. Neither replaces the native store. The 1.0.97 help listed no `--image` flag. |

| Native input | [Adapter](../../harness_adapters.py) mapping, 11 Dec 2026 |
|---|---|
| `summary.json` | `info.id` for invoker detection. A nonempty string `reasoning_effort` supplies one session effort, filtered by the card allowlist, and adds the summary to the fingerprint. |
| `events.jsonl` | Each string `ts` gives a timing tick. Each `turn_started` gives one human turn, optional `model_id` and bypass when `yolo_mode` is true. |
| `interjected`, `turn_ended` | One interrupt per interjection. A turn end counts only for `outcome=cancelled` with `cancellation_category=permission_rejected`. |
| `tool_completed` | One call and result per `tool_call_id`. Map `tool_name` by [class](../design/harness-adapters.md#canonical-tool-classes), including `write` and `search_replace` as edits and `get_command_or_subagent_output` as a read. `success` passes. `error`, `invalid_tool` and `hook_denied` fail. Other outcomes stay unknown. |
| `updates.jsonl` | Flat or ACP `params.update` records. Join `tool_call` and `tool_call_update` by `toolCallId`. Use `rawInput.command` for shell calls and `rawOutput` fields `output`, `stdout`, `stderr` or fallback `content[].content.text` for results. |
| `turn_completed.usage` | Last cumulative `inputTokens` and `outputTokens` only. Input already includes cache reads. |
| `compaction_checkpoints/` | One compaction if the directory has entries. |
| Known limit · `task_backgrounded` | A successful shell launch can precede command completion. The grader counts the launch and leaves the final exit status unverified. It never reads `terminal/<id>.log`. |

[Grok fixtures](../../grok_session_cases.py) · [Test runner](../../test_grade_session.py) · [Research index](./INDEX.md)
