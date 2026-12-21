"""Tests for session-sweep/scripts/scan_local_sessions.py."""
import json
import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "session-sweep" / "scripts" / "scan_local_sessions.py"


def write_session(root, project, sid, records):
    d = root / project
    d.mkdir(parents=True, exist_ok=True)
    with open(d / f"{sid}.jsonl", "w") as fh:
        for r in records:
            fh.write(json.dumps(r) + "\n")


def run(root, *args):
    out = subprocess.run([sys.executable, str(SCRIPT), "--root", str(root), *args],
                         capture_output=True, text=True, check=False)
    return out.returncode, [json.loads(l) for l in out.stdout.splitlines() if l.strip()]


def rec(kind, text, ts, **extra):
    content = text if kind == "user" else [{"type": "text", "text": text}]
    base = {"type": kind, "cwd": "/src/app", "gitBranch": "main", "timestamp": ts,
            "message": {"role": kind, "content": content}}
    base.update(extra)
    return base


def test_summarizes_first_and_last_turns(tmp_path):
    write_session(tmp_path, "-src-app", "s1", [
        rec("user", "first ask", "2026-12-01T10:00:00Z"),
        rec("assistant", "working on it", "2026-12-01T10:01:00Z"),
        rec("user", "<system-reminder>ignore me</system-reminder>", "2026-12-01T10:02:00Z"),
        rec("user", "second ask", "2026-12-01T10:03:00Z", gitBranch="feat/x"),
        rec("assistant", "done", "2026-12-01T10:04:00Z", gitBranch="feat/x"),
        {"type": "attachment", "timestamp": "2026-12-01T10:05:00Z"},
        "a bare JSON string, not a record",
    ])
    code, rows = run(tmp_path)
    assert code == 0 and len(rows) == 1
    r = rows[0]
    assert r["first_user_prompt"] == "first ask"
    assert r["last_user_prompt"] == "second ask"
    assert r["last_assistant_text"] == "done"
    assert r["user_turns"] == 2 and r["git_branch"] == "feat/x"
    assert r["last_ts"] == "2026-12-01T10:04:00Z"


def test_since_filters_old_sessions_and_sidechains_ignored(tmp_path):
    write_session(tmp_path, "p", "old", [rec("user", "old", "2020-01-01T00:00:00Z")])
    write_session(tmp_path, "p", "new", [
        rec("user", "new", "2099-01-01T00:00:00Z"),
        rec("assistant", "sub-agent text", "2099-01-01T00:01:00Z", isSidechain=True),
    ])
    code, rows = run(tmp_path, "--since", "30d")
    assert code == 0
    assert [r["session_id"] for r in rows] == ["new"]
    assert rows[0]["last_assistant_text"] is None


def test_empty_root_exits_nonzero(tmp_path):
    code, rows = run(tmp_path)
    assert code == 1 and rows == []
