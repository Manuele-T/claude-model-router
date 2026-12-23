#!/usr/bin/env python3
"""PreToolUse hook for data/tasks-v36.md, Part 1: end a run once the choice is made, or at a cost limit.

Usage, set by scripts/offline-cap/claude:  stop_hook_cap.py pick|load CAP_USD RECORD_FILE

  pick: stops when the first helper is about to start, or when the background wait for Haiku's answer is
        about to start (mode 3, the handoff is saved by then). Same as scripts/stop_hook.py.
  load: stops when the model-router skill is about to load, or a helper is about to start.
  Both: stop at the first tool call after the session has cost CAP_USD.

The limit lives here because Claude Code shows --max-budget-usd to the model, and a visible budget could
change what it picks. Every other call passes without a word.
"""
import json
import re
import sys
import time

PRICE = {"input_tokens": 4, "cache_creation_input_tokens": 8, "cache_read_input_tokens": 0.2, "output_tokens": 20}  # Opus 5.6, USD/MTok


def spent(path):
    seen = {}
    try:
        for line in open(path, errors="replace"):
            try:
                m = json.loads(line).get("message")
            except ValueError:
                continue
            if isinstance(m, dict) and m.get("role") == "assistant" and m.get("usage"):
                seen[m.get("id")] = m["usage"]
    except OSError:
        return 0
    return sum((u.get(k) or 0) * p for u in seen.values() for k, p in PRICE.items()) / 1e6


def main():
    kind, cap, record = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    call = json.load(sys.stdin)
    tool, inp = call.get("tool_name"), call.get("tool_input") or {}
    why = None
    if tool in ("Agent", "Task"):
        why = "helper"
    elif kind == "pick" and tool == "Bash" and inp.get("run_in_background") \
            and "haiku-answer.md" in inp.get("command", "") and re.search(r"\b(sleep|until|while)\b", inp["command"]):
        why = "wait"
    elif kind == "load" and tool == "Skill" and "model-router" in str(inp.get("skill", "")):
        why = "skill"
    cost = spent(call.get("transcript_path") or "")
    if not why and cost >= cap:
        why = "cap"
    if not why:
        return
    # Parallel Agent calls can each fire the hook: the first one decides, the rest only add a line.
    with open(record, "a") as f:
        f.write(json.dumps({"why": why, "time": time.time(), "session": call.get("session_id"), "spent": round(cost, 3),
                            "description": inp.get("description"), "model": inp.get("model")}) + "\n")
    print(json.dumps({"continue": False, "stopReason": "benchmark run ends here",
                      "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "benchmark run ends here"}}))


if __name__ == "__main__":
    main()
