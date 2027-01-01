#!/usr/bin/env python3
"""PreToolUse hook for data/tasks-v56.md: end a run as soon as the skill writes its log line, which holds the choice.

Usage, set by scripts/offline-log/claude:  stop_hook_log.py CAP_USD RECORD_FILE
Also ends when a helper is about to start, or at the first tool call after the session has cost CAP_USD.
The log line isn't written: the record file keeps the command instead. Nothing reaches the model before that.
"""
import json
import sys
import time

from stop_hook_cap import spent

cap, record = float(sys.argv[1]), sys.argv[2]
call = json.load(sys.stdin)
tool, inp = call.get("tool_name"), call.get("tool_input") or {}
cost = spent(call.get("transcript_path") or "")
command = str(inp.get("command", ""))
why = ("log" if tool == "Bash" and "routing.log" in command and ">>" in command
       else "helper" if tool in ("Agent", "Task") else "cap" if cost >= cap else None)
if why:
    with open(record, "a") as f:
        f.write(json.dumps({"why": why, "time": time.time(), "session": call.get("session_id"), "spent": round(cost, 3),
                            "command": command if why == "log" else None, "model": inp.get("model")}) + "\n")
    print(json.dumps({"continue": False, "stopReason": "benchmark run ends here",
                      "hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "benchmark run ends here"}}))
