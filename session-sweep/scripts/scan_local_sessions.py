#!/usr/bin/env python3
"""Summarize local Claude Code session transcripts, one JSON record per line.

Reads ~/.claude/projects/*/*.jsonl (or --root) and prints, for each session:
id, cwd, git branch, first/last timestamp, turn counts, the first and last
user prompts, and the last assistant text. Read-only; standard library only.

Usage:
  python3 scan_local_sessions.py [--root DIR] [--since 30d|2026-12-01] [--max-chars 400]
"""
import argparse
import glob
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone


def parse_since(value):
    if not value:
        return None
    m = re.fullmatch(r"(\d+)([dh])", value)
    if m:
        n, unit = int(m.group(1)), m.group(2)
        delta = timedelta(days=n) if unit == "d" else timedelta(hours=n)
        return datetime.now(timezone.utc) - delta
    dt = datetime.fromisoformat(value)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def parse_ts(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def text_of(message):
    """Return the plain text of a message's content, skipping tool calls/results."""
    content = (message or {}).get("content")
    if isinstance(content, str):
        return content
    parts = []
    if isinstance(content, list):
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
    return "\n".join(parts)


def clip(text, n):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= n else text[: n - 1] + "…"


def is_real_user_prompt(text):
    # Skip harness-injected messages (tool results have no text blocks already).
    t = text.strip()
    return bool(t) and not t.startswith("<system-reminder>") and not t.startswith("<local-command")


def scan_file(path, max_chars):
    rec = {
        "session_id": os.path.splitext(os.path.basename(path))[0],
        "file": path,
        "cwd": None,
        "git_branch": None,
        "first_ts": None,
        "last_ts": None,
        "user_turns": 0,
        "assistant_turns": 0,
        "first_user_prompt": None,
        "last_user_prompt": None,
        "last_assistant_text": None,
    }
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(d, dict):
                continue
            kind = d.get("type")
            if kind not in ("user", "assistant") or d.get("isSidechain"):
                continue
            rec["cwd"] = rec["cwd"] or d.get("cwd")
            rec["git_branch"] = d.get("gitBranch") or rec["git_branch"]
            ts = d.get("timestamp")
            if ts:
                rec["first_ts"] = rec["first_ts"] or ts
                rec["last_ts"] = ts
            text = text_of(d.get("message"))
            if kind == "user" and is_real_user_prompt(text):
                rec["user_turns"] += 1
                if rec["first_user_prompt"] is None:
                    rec["first_user_prompt"] = clip(text, max_chars)
                rec["last_user_prompt"] = clip(text, max_chars)
            elif kind == "assistant" and text.strip():
                rec["assistant_turns"] += 1
                rec["last_assistant_text"] = clip(text, max_chars)
    return rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    ap.add_argument("--since", help="only sessions active since: 30d, 12h, or an ISO date")
    ap.add_argument("--max-chars", type=int, default=400)
    args = ap.parse_args()

    since = parse_since(args.since)
    files = sorted(glob.glob(os.path.join(args.root, "*", "*.jsonl")))
    if not files:
        print(f"no transcripts found under {args.root}", file=sys.stderr)
        return 1
    count = 0
    for path in files:
        rec = scan_file(path, args.max_chars)
        if rec["user_turns"] == 0:
            continue
        last = parse_ts(rec["last_ts"])
        if since and last and last < since:
            continue
        print(json.dumps(rec, ensure_ascii=False))
        count += 1
    print(f"{count} session(s) from {len(files)} transcript file(s)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
