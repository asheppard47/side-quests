"""Local JSON and JSONL readers for session adapters."""
import json


def read_json_object(path):
    """Optional session metadata. Ignore unreadable and non-object summaries."""
    try:
        if path.is_file():
            data = json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
            if isinstance(data, dict):
                return data
    except (OSError, ValueError, RecursionError):
        pass
    return {}


def _iter_jsonl(path):
    """JSON objects only: malformed lines and non-object records are skipped."""
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            try:
                rec = json.loads(line)
            except (json.JSONDecodeError, RecursionError):
                continue
            if isinstance(rec, dict):
                yield rec
