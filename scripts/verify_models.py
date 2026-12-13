#!/usr/bin/env python3
"""
verify_models.py - checks Claude Code subagent routing and counts tokens per model.

What it does
  1. Scans Claude Code transcripts (~/.claude/projects/**/*.jsonl).
  2. Finds every Agent/Task call the orchestrator made and the model it asked for.
  3. Finds the matching subagent transcript and the model that actually ran.
  4. Flags mismatches (asked for haiku, got opus) and fallbacks (switched model mid-run).
  5. Totals tokens per model and estimates "limit cost" vs. running everything on Opus.

Usage
  python3 verify_models.py                     # everything
  python3 verify_models.py --since 2026-10-14  # only sessions from this date (UTC)
  python3 verify_models.py --project myrepo    # only projects whose folder name contains this
  python3 verify_models.py --csv out.csv       # also write per-subagent rows to a CSV

The cost figures use API prices as a proxy for how fast each model drains a
subscription's usage limits. That is an assumption - label it as one.
"""

import argparse
import csv
import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

# USD per million tokens: Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2 list prices (checked 2026-12-13 on
# https://platform.claude.com/docs/en/about-claude/pricing). A family's other versions are priced here as
# the one listed, so sessions on older models can come out too low.
# Haiku 5.5 rises to $0.50 / $2.50 for prompts over 100K tokens: those requests are
# totalled separately as "haiku>100k".
HAIKU_LONG_PROMPT = 100_000
PRICES = {
    "haiku":  {"in": 0.10, "out": 0.50, "cache_read": 0.01},
    "haiku>100k": {"in": 0.50, "out": 2.50, "cache_read": 0.05},
    "sonnet": {"in": 2.0,  "out": 10.0, "cache_read": 0.10},
    "opus":   {"in": 4.0,  "out": 20.0, "cache_read": 0.20},
    "fable":  {"in": 8.0,  "out": 40.0, "cache_read": 0.20},
}
# Cache writes cost a multiple of the input price, depending on how long the cache lasts. In my runs the
# main sessions wrote 1-hour caches and subagents 5-minute ones; the transcript says which.
CACHE_WRITE_MULT = 1.25
CACHE_WRITE_1H_MULT = 2.0

PROJECTS_DIR = Path(os.path.expanduser("~/.claude/projects"))
AGENT_TOOL_NAMES = {"Agent", "Task"}


def family(model: str) -> str:
    """Map a full model id (claude-haiku-5-5-...) or alias to a family name."""
    m = (model or "").lower()
    for fam in ("haiku", "sonnet", "opus", "fable"):
        if fam in m:
            return fam
    if m in ("", "inherit", None):
        return "inherit"
    return m


def read_jsonl(path: Path):
    with path.open(encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def text_of(content) -> str:
    """Flatten a message's content (string or list of blocks) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(block.get("text", ""))
        return "\n".join(parts)
    return ""


def parse_ts(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None


def is_subagent_file(path: Path, first_entries) -> bool:
    if "subagents" in path.parts or path.name.startswith("agent-"):
        return True
    return any(e.get("isSidechain") for e in first_entries)


def scan(since, project_filter):
    usage = defaultdict(lambda: {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0, "cache_write_1h": 0, "calls": 0})
    requested = {}      # prompt text -> (requested family, description, session file)
    subagents = []      # dicts describing each subagent transcript
    seen_msg_ids = set()
    lead_msgs = []      # (session id, time, family, tokens) for every counted lead message
    sub_windows = {}    # session id -> [first, last] time seen in any of its subagent transcripts

    if not PROJECTS_DIR.exists():
        sys.exit(f"No transcripts found at {PROJECTS_DIR}")

    for path in PROJECTS_DIR.rglob("*.jsonl"):
        if project_filter and project_filter not in str(path):
            continue
        entries = list(read_jsonl(path))
        if not entries:
            continue

        first_ts = next((parse_ts(e.get("timestamp")) for e in entries if e.get("timestamp")), None)
        if since and first_ts and first_ts < since:
            continue

        sub = is_subagent_file(path, entries[:5])
        # Subagents live in <session id>/subagents/agent-*.jsonl next to <session id>.jsonl.
        session_id = path.parent.parent.name if "subagents" in path.parts else path.stem
        if sub:
            stamps = [t for t in (parse_ts(e.get("timestamp")) for e in entries) if t]
            if stamps:
                w = sub_windows.setdefault(session_id, [min(stamps), max(stamps)])
                w[0], w[1] = min(w[0], min(stamps)), max(w[1], max(stamps))
        actual_models = set()
        first_prompt = None
        sub_tokens = {"in": 0, "out": 0, "cache_read": 0, "cache_write": 0}

        for e in entries:
            msg = e.get("message") or {}
            role = msg.get("role") or e.get("type")

            # The first user message of a subagent transcript is the prompt it was given.
            if sub and first_prompt is None and role == "user":
                first_prompt = text_of(msg.get("content")).strip()

            if role != "assistant":
                continue

            model = msg.get("model")
            if model and model != "<synthetic>":
                actual_models.add(family(model))

            # Orchestrator side: record what model each Agent call asked for.
            if not sub and isinstance(msg.get("content"), list):
                for block in msg["content"]:
                    if (isinstance(block, dict) and block.get("type") == "tool_use"
                            and block.get("name") in AGENT_TOOL_NAMES):
                        inp = block.get("input") or {}
                        prompt = (inp.get("prompt") or "").strip()
                        if prompt:
                            requested[prompt] = (family(inp.get("model") or "inherit"),
                                                 inp.get("description", ""), str(path))

            # Token usage, de-duplicated by message id (one message can span several lines).
            u = msg.get("usage")
            if not u or not model:
                continue
            mid = msg.get("id") or e.get("uuid")
            if mid in seen_msg_ids:
                continue
            seen_msg_ids.add(mid)

            fam = family(model)
            prompt_tokens = sum(u.get(k, 0) or 0 for k in
                                ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
            if fam == "haiku" and prompt_tokens > HAIKU_LONG_PROMPT:
                fam = "haiku>100k"
            bucket = usage[fam]
            counts = token_counts(u)
            for k, n in counts.items():
                bucket[k] += n
            bucket["calls"] += 1
            if not sub:
                lead_msgs.append((session_id, parse_ts(e.get("timestamp")), fam, counts))
            if sub:
                for k in sub_tokens:
                    sub_tokens[k] += counts[k]

        if sub:
            subagents.append({
                "file": str(path),
                "prompt": first_prompt or "",
                "actual": ",".join(sorted(actual_models)) or "unknown",
                "tokens": sub_tokens,
            })

    return usage, requested, subagents, lead_msgs, sub_windows


def token_counts(u):
    """Token counts from one message's usage block. cache_write covers every cache write;
    cache_write_1h is the part of it that went to the 1-hour cache."""
    return {"in": u.get("input_tokens", 0) or 0,
            "out": u.get("output_tokens", 0) or 0,
            "cache_read": u.get("cache_read_input_tokens", 0) or 0,
            "cache_write": u.get("cache_creation_input_tokens", 0) or 0,
            "cache_write_1h": (u.get("cache_creation") or {}).get("ephemeral_1h_input_tokens", 0) or 0}


def cost(fam, t, as_family=None):
    p = PRICES.get(as_family or fam)
    if not p:
        return 0.0
    return (t["in"] * p["in"]
            + t["cache_read"] * p["cache_read"]
            + (t["cache_write"] - t["cache_write_1h"]) * p["in"] * CACHE_WRITE_MULT
            + t["cache_write_1h"] * p["in"] * CACHE_WRITE_1H_MULT
            + t["out"] * p["out"]) / 1_000_000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--since", help="only sessions starting on/after this date, YYYY-MM-DD (UTC)")
    ap.add_argument("--project", help="only transcript paths containing this text")
    ap.add_argument("--csv", help="write per-subagent rows to this CSV file")
    args = ap.parse_args()

    since = None
    if args.since:
        since = datetime.strptime(args.since, "%Y-%m-%d").replace(tzinfo=timezone.utc)

    usage, requested, subagents, lead_msgs, sub_windows = scan(since, args.project)

    # 1. Routing check
    rows, mismatches, fallbacks, unmatched = [], 0, 0, 0
    for s in subagents:
        req = requested.get(s["prompt"])
        if req:
            want, desc, _ = req
        else:
            want, desc = "unknown", ""
            unmatched += 1
        ran = [m for m in s["actual"].split(",") if m and m != "unknown"]
        if len(ran) > 1:
            status = "FALLBACK"          # switched model mid-run
            fallbacks += 1
        elif want in ("unknown", "inherit") or want in ran:
            status = "yes"
        else:
            status = "MISMATCH"
            mismatches += 1
        rows.append({"description": desc, "requested": want, "actual": s["actual"],
                     "ok": status,
                     "in": s["tokens"]["in"], "out": s["tokens"]["out"],
                     "cache_read": s["tokens"]["cache_read"], "cache_write": s["tokens"]["cache_write"],
                     "file": s["file"]})

    print("\n=== Routing check ===")
    print(f"Subagents found: {len(subagents)}   mismatches: {mismatches}   "
          f"fallbacks: {fallbacks}   could not pair with an Agent call: {unmatched}")
    for r in rows:
        if r["ok"] in ("MISMATCH", "FALLBACK"):
            print(f"  {r['ok']:<9} asked {r['requested']:<7} ran {r['actual']:<14} {r['description'][:60]}")

    # 2. Tokens and estimated cost per model
    print("\n=== Tokens by model (all sessions in scope) ===")
    print(f"{'model':<11}{'calls':>7}{'input':>12}{'output':>12}{'cache rd':>13}{'cache wr':>12}{'est. $':>10}")
    total, total_if_opus = 0.0, 0.0
    for fam in sorted(usage):
        t = usage[fam]
        c = cost(fam, t)
        total += c
        total_if_opus += cost(fam, t, as_family="opus")
        print(f"{fam:<11}{t['calls']:>7}{t['in']:>12,}{t['out']:>12,}{t['cache_read']:>13,}{t['cache_write']:>12,}{c:>10.2f}")
    print(f"\nEstimated cost as routed:       ${total:.2f}")
    print(f"Same tokens if all ran on Opus: ${total_if_opus:.2f}")
    if total_if_opus:
        print(f"Saving vs all-Opus:             {100 * (1 - total / total_if_opus):.0f}%")
    print("(API prices used as a proxy for subscription limit usage. Assumes the same"
          " token counts on Opus, which is only approximate.)")

    # 3. Cache reads: most tokens, but a smaller share of the cost. How a subscription weights
    # them isn't public, so this share says how much the API-price proxy leans on that guess.
    keys = ("in", "out", "cache_read", "cache_write")
    all_tokens = sum(usage[f][k] for f in usage for k in keys)
    cr_tokens = sum(usage[f]["cache_read"] for f in usage)
    cr_cost = sum(usage[f]["cache_read"] * PRICES[f]["cache_read"] for f in usage if f in PRICES) / 1_000_000
    if all_tokens and total:
        print(f"\nCache reads: {100 * cr_tokens / all_tokens:.0f}% of tokens, "
              f"{100 * cr_cost / total:.0f}% of estimated cost")

    # 4. Lead cost by phase, for sessions with subagents: before the first helper started
    # (reading, planning, splitting), while helpers ran, and after the last one finished
    # (merging and checking their results: the two can't be told apart in one session).
    phases = defaultdict(lambda: defaultdict(float))
    for sid, ts, fam, t in lead_msgs:
        w = sub_windows.get(sid)
        if not w or ts is None:
            continue
        ph = "before helpers" if ts < w[0] else "after helpers" if ts > w[1] else "while helpers ran"
        phases[ph][fam] += cost(fam, t)
    if phases:
        print("\nLead cost by phase (sessions with subagents):")
        for ph in ("before helpers", "while helpers ran", "after helpers"):
            split = ", ".join(f"{f} ${c:.2f}" for f, c in sorted(phases[ph].items()))
            print(f"  {ph:<18} ${sum(phases[ph].values()):.2f}" + (f" ({split})" if split else ""))
        print("  (after helpers = merging plus checking their claims)")

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["description"])
            w.writeheader()
            w.writerows(rows)
        print(f"\nWrote {len(rows)} rows to {args.csv}")


if __name__ == "__main__":
    main()
