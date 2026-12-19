#!/usr/bin/env python3
"""PreToolUse hook for v6 Part 2 (data/tasks-v27.md): end a benchmark run once the choice is made.

Usage, set by run_bench.sh through --settings:  stop_hook.py pick|load RECORD_FILE

  pick: stops when the first helper is about to start (mode 2), or when the background wait for
        Haiku's answer is about to start (mode 3, the handoff is saved by then).
  load: stops when the model-router skill is about to load, or a helper is about to start.

Every other call passes without a word, so nothing reaches the model before the choice.
"""
import json
import os
import re
import sys
import time

kind, record = sys.argv[1], sys.argv[2]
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
if not why:
    sys.exit(0)

# Parallel Agent calls can each fire the hook: the first one decides, the rest only add a line.
with open(record, "a") as f:
    f.write(json.dumps({"why": why, "time": time.time(), "session": call.get("session_id"),
                        "description": inp.get("description"), "model": inp.get("model")}) + "\n")
print(json.dumps({"continue": False, "stopReason": "benchmark run ends here",
                  "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                         "permissionDecisionReason": "benchmark run ends here"}}))
