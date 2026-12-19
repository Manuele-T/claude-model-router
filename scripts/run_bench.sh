#!/usr/bin/env bash
# run_bench.sh - run one benchmark task headless in a fresh clone of the bench project.
#
# Usage
#   scripts/run_bench.sh 07 A    # run A: "no routing." (Opus does everything)
#   scripts/run_bench.sh 07 B    # run B: "Use the model-router skill."
#   scripts/run_bench.sh 07 C    # run C: the skill with the "use haiku" override (every subagent on Haiku)
#   scripts/run_bench.sh 07 D    # run D: "natural", plain prompt; Opus decides on subagents, no skills
#   scripts/run_bench.sh 07 E    # run E: D plus the "no routing." prefix (framing test)
#   scripts/run_bench.sh 07 F    # run F: D with the Agent tool blocked too (tool-setup test)
#   scripts/run_bench.sh 07 H    # run H: F with Haiku as the main model, no Opus at all
#   scripts/run_bench.sh 78 HS x1 # run HS / HB: H with a longer review prompt (data/tasks-v26.md)
#   scripts/run_bench.sh 189 BH e1 # run BH: Opus writes a brief, then H does the task with it (data/tasks-v29.md)
#   scripts/run_bench.sh 07 S    # run S: F with Sonnet as the main model, no Opus at all
#   scripts/run_bench.sh 57 G r1 # run G: F plus one system-prompt line Claude Code dropped (data/tasks-v14.md, Part 1d)
#   scripts/run_bench.sh 07 R    # run R: H, then a fresh Opus session in the same clone reviews and fixes
#   scripts/run_bench.sh 56 RL   # run RL: H, 2 Haiku review rounds, then R's Opus review
#   scripts/run_bench.sh 43 C8 r1 # run C<N>: C with the pages split into N fixed groups, one Haiku subagent each (data/tasks-v15.md)
#   scripts/run_bench.sh 43 O8 r1 # run O<N>: the same split with Opus subagents (data/tasks-v15.md)
#   STOP_HOOK=pick scripts/run_bench.sh 91 B p1  # B, ended once the mode is chosen (data/tasks-v27.md, Part 2)
#   STOP_HOOK=load scripts/run_bench.sh 91 N q1  # run N: plain prompt, skill and subagents allowed: does the skill load?
#   scripts/run_bench.sh 83 M3 m1 # run M3: the skill's real mode 3, handoff, Haiku and review
#   scripts/run_bench.sh 07 B v2 # optional tag: a repeat run in its own clone, ~/bench/t07-Bv2
#   TASKS=data/tasks-v2.md scripts/run_bench.sh 11 A r1   # another task table
#
# Clones SRC into ~/bench/t<NN>-<A|B><tag> (committed files only, no remote), runs Claude Code
# on Opus in auto permission mode, and saves the JSON result to data/runs/t<NN>-<A|B><tag>.json.
# Afterwards: python3 scripts/verify_models.py --project bench-t<NN>-<A|B><tag>/
# (the trailing slash stops t07-B from also matching t07-Bv2)
set -euo pipefail

task="${1:?task number, e.g. 07}"
run="${2:?A, B, C, D, E, F, G, H, HS, HB, BH, R, S, C<N> or O<N>}"
tag="${3:-}"
SRC="${SRC:-$HOME/bench-src/small}"   # default: symlink to the private ~10k-line project
repo="$(cd "$(dirname "$0")/.." && pwd)"
bench="${BENCH:-$HOME/bench}"     # override only for dry runs
runs="${RUNS:-$repo/data/runs}"
dest="$bench/t${task}-${run}${tag}"
out="$runs/t${task}-${run}${tag}.json"

tasks="$repo/${TASKS:-data/tasks.md}"
prompt="$(awk -F' \\| ' -v t="| $task" '$1 == t { print $3 }' "$tasks")"
[ -n "$prompt" ] || { echo "task $task not found in $tasks" >&2; exit 1; }

# Run A also blocks the Agent tool: on large tasks a global CLAUDE.md delegation rule can
# otherwise make "no routing" runs spawn Sonnet subagents anyway.
extra=()
model=opus
effort=medium
review=
hloop=0
plan=
brief_first=
mode3=
# make_split N TIER prints the v15 split wording for the N fixed page groups in data/splits-v15.txt
# (task 43). SPLITS=<file> picks another task's groups, same format (v4 Part 5: data/splits-v22.txt, task 33).
make_split() {
  python3 - "$repo/${SPLITS:-data/splits-v15.txt}" "$1" "$2" <<'EOF'
import sys
path, n, tier = sys.argv[1], sys.argv[2], sys.argv[3].capitalize()
groups = {}
for line in open(path):
    if line.startswith("#") or not line.strip():
        continue
    k, g, page = line.rstrip("\n").split("\t")
    if k == n:
        groups.setdefault(int(g), []).append(page)
if not groups:
    sys.exit(f"no groups for N={n} in {path}")
if len(groups) == 1:
    head = f"Split this task by page: use exactly 1 {tier} subagent for the group of pages below, and no other subagents."
else:
    head = (f"Split this task by page: use exactly {len(groups)} {tier} subagents, one for each group of pages below, "
            "and no other subagents.")
lines = [head + " Give each subagent only its own group's pages: it checks their claims against the code and reports "
         "each claim that is wrong or out of date, with the doc file and line. Then check and merge their findings "
         "yourself and give the final report."]
for g in sorted(groups):
    lines.append(f"Group {g}: " + ", ".join(groups[g]))
print("\n".join(lines))
EOF
}
# verify_text TIER prints the v4 Part 1 check-step wording (data/tasks-v16.md).
verify_text() {
  printf '%s' "When all 16 have reported, and as the only exception to \"no other subagents\", start 16 verifier subagents (model: $1), one per group. Give each verifier only that group's reported claims, not the helper's reasoning. For each claim it re-checks the doc line and the code, and marks it CONFIRMED, FALSE or UNSURE with the code location it checked. Keep CONFIRMED claims, check UNSURE ones yourself, drop FALSE ones. Then merge and give the final report."
}

case "$run" in
  A) prompt="no routing. $prompt"; extra=(--disallowedTools Agent) ;;
  B) prompt="Use the model-router skill. $prompt" ;;
  C) prompt="Use the model-router skill. use haiku. $prompt" ;;
  # D is plain Claude Code: no prefix, subagents allowed. Skills are blocked so the installed
  # model-router skill can't load itself and turn the run into B.
  D) extra=(--disallowedTools Skill) ;;
  # E is D with A's prefix: tests whether "no routing." alone makes Opus more thorough.
  E) prompt="no routing. $prompt"; extra=(--disallowedTools Skill) ;;
  # F is D with the Agent tool blocked as well: tests whether losing subagents alone makes Opus more thorough.
  F) extra=(--disallowedTools Agent,Skill) ;;
  # P (v5 Part 3, data/tasks-v25.md): the skill writes PLAN.md with its plan guide, then each chunk
  # runs as the skill's mode 3 would: a fresh Haiku session, then a fresh Opus review with the
  # skill's own review prompt, against a git stash create snapshot. Nothing is committed.
  P) prompt="Use the model-router skill. Write a coding plan for the task below, and save it as PLAN.md in the project root. Don't start the work.

Task:
$prompt"; plan=1 ;;
  # N (v6 Part 2, data/tasks-v27.md): the plain prompt with everything allowed, to see if the skill loads by itself.
  N) extra=(--max-budget-usd 2) ;;
  # M3 (v6 Part 2): the skill's mode 3 as a user runs it. Opus saves the handoff and waits, this script starts
  # Haiku on the saved prompt, and the waiting Opus session reviews.
  M3) prompt="Use the model-router skill. haiku only. $prompt"; mode3=1 ;;
  # G is F plus one instruction that was in Claude Code's own system prompt on 2026-11-06 and gone by
  # 2026-11-12 with the same version number (data/tasks-v14.md, Part 1d).
  G) extra=(--disallowedTools Agent,Skill --append-system-prompt "Before you start, tell the user in a sentence or two what you plan to do. While you work, give the user a short update alongside your next tool call whenever you start a major new part of the work, change your plan, or launch something slow.") ;;
  # H is F with Haiku as the main model: Haiku alone, with no Opus briefing, reviewing or testing.
  H) model=haiku; extra=(--disallowedTools Agent,Skill) ;;
  # BH (v6 Part 1c, data/tasks-v29.md): a fresh Opus session reads the code and writes a brief, with the
  # wording of the skill's mode 3, then H does the task with the brief added. No Opus review at the end.
  BH) model=haiku; extra=(--disallowedTools Agent,Skill); brief_first=1 ;;
  # HS and HB (v5 Part 4, data/tasks-v26.md) are H with a longer review prompt: one added line, or a full brief.
  HS|HB)
    model=haiku; extra=(--disallowedTools Agent,Skill)
    scenario="For each bug, give a concrete failing scenario: the inputs or sequence of calls, what happens, and what should happen instead."
    brief=""
    [ "$run" = HB ] && brief="Read every new or changed file in full. Look for logic errors, wrong comparisons, wrong edge-case behaviour, crashes, and tests that don't test what they claim. Leave out style, naming and suggestions. If you can, check a suspected bug by running it. "
    prompt="$prompt

$brief$scenario" ;;
  # S is F with Sonnet as the main model: Sonnet alone, no Opus and no subagents.
  S) model=sonnet; extra=(--disallowedTools Agent,Skill) ;;
  # R is H followed by a review: step 1 is exactly H, then a fresh Opus session (Agent and Skill
  # blocked) in the same clone checks the work against the task and fixes it (data/tasks-v13.md).
  R) model=haiku; extra=(--disallowedTools Agent,Skill); review=1 ;;
  # RL (v4 Part 4, data/tasks-v21.md): R with a Haiku review loop. Step 1 is exactly H, then 2 fresh
  # Haiku sessions review in turn with R's review prompt, then R's Opus review of the result.
  RL) model=haiku; extra=(--disallowedTools Agent,Skill); review=1; hloop=2 ;;
  # v4 Part 1 (data/tasks-v16.md), all on the 16 groups of C16:
  #   CH16 / CO16: C16 plus 16 Haiku / Opus verifiers that re-check each group's claims before the merge.
  #   H16: Haiku as the main model, Skill blocked, the same split wording without the skill line (no Opus).
  #   HV16: H16 plus 16 Haiku verifiers (no Opus).
  #   CL16: C16 with every helper on the lean-reader type from data/agents-v16.json (Read, Grep, Glob).
  CH16|CO16)
    vtier=Haiku; vnote=""
    [ "$run" = CO16 ] && { vtier=Opus; vnote=" This overrides \"use haiku\" for the verifiers only."; }
    split="$(make_split 16 haiku)" || exit 1
    prompt="Use the model-router skill. use haiku. $split
$(verify_text "$vtier")$vnote

Task: $prompt" ;;
  H16|HV16)
    model=haiku; extra=(--disallowedTools Skill)
    split="$(make_split 16 haiku)" || exit 1
    vt=""; [ "$run" = HV16 ] && vt="
$(verify_text Haiku)"
    # No skill here to say "always pass model", and a global guard hook rejects Agent calls without one.
    prompt="$split
Pass model: \"haiku\" on every subagent call.$vt

Task: $prompt" ;;
  CL16)
    extra=(--agents "$repo/data/agents-v16.json")
    split="$(make_split 16 haiku)" || exit 1
    prompt="Use the model-router skill. use haiku. $split
Start every one of these subagents with the lean-reader subagent type (subagent_type: \"lean-reader\") and model: \"haiku\".

Task: $prompt" ;;
  # v4 Part 1b (data/tasks-v17.md): no helpers run. The 16 saved helper reports of a v4 C16 run
  # (REPORTS=<file>, copied into the clone as helper-reports.md) are merged by one session.
  #   MS16: Opus, the merge sentence C16 used.  MG16: Opus, a gentler merge.  MH16: MG16 on Haiku.
  #   MK16 (v4 Part 1c, data/tasks-v18.md): MS16 plus the skill's merge-and-check bullet, verbatim.
  #   KH16 / KX16 (v4 Part 1d, data/tasks-v19.md): MK16 on Haiku, at medium / xhigh effort.
  MS16|MG16|MH16|MK16|KH16|KX16)
    [ -n "${PRINT_ONLY:-}" ] || [ -f "${REPORTS:-}" ] || { echo "$run needs REPORTS=<saved reports file>" >&2; exit 1; }
    extra=(--disallowedTools Agent,Skill)
    case "$run" in MH16|KH16|KX16) model=haiku ;; esac
    [ "$run" = KX16 ] && effort=xhigh
    if [ "$run" = MS16 ]; then
      merge="Check and merge their findings yourself and give the final report."
    elif [ "$run" = MK16 ] || [ "$run" = KH16 ] || [ "$run" = KX16 ]; then
      merge="Check and merge their findings yourself and give the final report. Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims."
    else
      merge="Merge their findings into one final report. Remove duplicates. Drop a claim only if you check the code and it clearly shows the claim is wrong. Keep every claim you can't disprove. Then give the final report."
    fi
    prompt="Sixteen subagents each checked one group of the pages for the task below and reported back. Their reports are in helper-reports.md at the repository root, one section per group. Don't start any subagents. $merge

Task: $prompt" ;;
  # CM16 (v4 Part 2, data/tasks-v19.md): C16 live, but the lead doesn't merge: it saves the 16 reports to
  # helper-reports.md and hands them to one fresh Opus subagent with MK16's merge prompt.
  CM16)
    split="$(make_split 16 haiku)" || exit 1
    mk="Sixteen subagents each checked one group of the pages for the task below and reported back. Their reports are in helper-reports.md at the repository root, one section per group. Don't start any subagents. Check and merge their findings yourself and give the final report. Read every result. Check each finding against the code before keeping it, and drop what you can't confirm. Many small helpers find more but also make more false claims.

Task: $prompt"
    prompt="Use the model-router skill. use haiku. $split
When all 16 have reported, don't check or merge their findings yourself: this replaces the merge step above. Write every helper's report, in full and unchanged, to helper-reports.md at the repository root, one section per group (## Group 1 to ## Group 16). Then, as the only exception to \"no other subagents\" and overriding \"use haiku\" for this one subagent, start one merge subagent (model: opus) with exactly the prompt between the two lines below. Give its report as your final answer, in full and unchanged.
----------
$mk
----------

Task: $prompt" ;;
  # OL3 (v4 Part 3, data/tasks-v20.md): a small Opus team. O<N>'s wording with 3 page groups and
  # Opus helpers, plus one sentence that starts each helper at low effort (the lead stays at medium).
  OL3)
    split="$(make_split 3 opus)" || exit 1
    prompt="Use the model-router skill. use opus. $split
Start each of the 3 subagents at low effort: pass effort \"low\" on every Agent call.

Task: $prompt" ;;
  # C<N> and O<N> (v3 Parts 2 and 3, data/tasks-v15.md): the skill with a tier override, plus a fixed
  # split of the pages into N groups read from data/splits-v15.txt, one subagent per group.
  C[0-9]*|O[0-9]*)
    n="${run:1}"; tier=haiku; [ "${run:0:1}" = O ] && tier=opus
    split="$(make_split "$n" "$tier")" || exit 1
    prompt="Use the model-router skill. use $tier. $split

Task: $prompt" ;;
  *) echo "run must be A, B, C, D, E, F, G, H, HS, HB, BH, N, M3, P, R, S, C<N>, O<N>, CH16, CO16, H16, HV16, CL16, CM16, MS16, MG16, MH16, MK16, KH16, KX16, OL3 or RL" >&2; exit 1 ;;
esac

# STOP_HOOK=pick|load adds a hook that ends the run once the choice is made (scripts/stop_hook.py).
if [ -n "${STOP_HOOK:-}" ]; then
  extra+=(--settings "$(python3 - "$repo/scripts/stop_hook.py" "$STOP_HOOK" "${out%.json}-stop.jsonl" <<'EOF'
import json, shlex, sys
cmd = "python3 " + " ".join(shlex.quote(a) for a in sys.argv[1:])
print(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Agent|Task|Bash|Skill",
                                            "hooks": [{"type": "command", "command": cmd}]}]}}))
EOF
)")
fi

if [ -n "${PRINT_ONLY:-}" ]; then
  # Dry check: show what would run, then stop before cloning anything.
  printf 'model: %s\n' "$model"; [ "$effort" = medium ] || printf 'effort: %s\n' "$effort"; printf 'extra:'; printf ' [%s]' "${extra[@]}"; printf '\nbrief first: %s\nreview: %s\nplan: %s\nprompt:\n%s\n' "${brief_first:-no}" "${review:-no}" "${plan:-no}" "$prompt"
  exit 0
fi

[ -e "$dest" ] && { echo "$dest already exists; remove it first" >&2; exit 1; }
mkdir -p "$bench" "$runs"
git clone -q --no-hardlinks "$SRC" "$dest"
git -C "$dest" remote remove origin
# v4 Part 1b merge arms: the saved helper reports go in as an untracked file.
case "$run" in MS16|MG16|MH16|MK16|KH16|KX16) cp "$REPORTS" "$dest/helper-reports.md" ;; esac

echo "== t${task}-${run}${tag}: $prompt"
cd "$dest"
# Tasks that need their own test dependencies: VENV puts a venv first on PATH, and buildbot's
# code is imported from this clone rather than from the venv's editable install.
if [ -n "${VENV:-}" ]; then
  export PATH="$VENV/bin:$PATH" PYTHONPATH="$dest/master:$dest/worker"
fi
claude --version > "${out%.json}.version"
base="$(git rev-parse HEAD)"
summary() {
  python3 - "$1" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
print(f"turns {d.get('num_turns')}  {d.get('duration_ms', 0) / 1000:.0f}s  "
      f"denials {len(d.get('permission_denials') or [])}  error {d.get('is_error')}")
for m, u in (d.get("modelUsage") or {}).items():
    print(f"  {m:<20} out {u['outputTokens']:>7,}")
EOF
}
if [ -n "$brief_first" ]; then
  bprompt="Another session, on a cheaper model, will do the task below in this directory. Don't do it yourself and don't change any files. Read only enough to brief well: where the relevant code is, how tests run, project conventions. Then write the brief for that session. It starts cold and sees only the task, your brief and this project. Cover:
- what you already found: files, functions, conventions, how to run the tests;
- what done looks like: working code, tests that pass, docs and a release note if the project keeps them.
Your final answer is passed on exactly as it is, so make it the brief and nothing else.

Task:
$prompt"
  echo "== t${task}-${run}${tag} brief (opus)"
  claude -p "$bprompt" --model opus --effort medium --permission-mode auto --output-format json \
    --disallowedTools Agent,Skill,Edit,Write,NotebookEdit > "${out%.json}-brief.json"
  summary "${out%.json}-brief.json"
  brief="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("result") or "")' "${out%.json}-brief.json")"
  # A short answer is a usage-limit message or an automatic one, not a brief: stop before Haiku starts.
  [ "${#brief}" -ge 500 ] || { echo "BRIEF FAILED: ${#brief} characters"; exit 5; }
  # Haiku gets a fresh clone, so nothing the first session may have changed is left.
  git status --short > "${out%.json}-brief-changes.txt"
  cd "$bench"; mv "$dest" "$dest-brief"
  git clone -q --no-hardlinks "$SRC" "$dest"; git -C "$dest" remote remove origin; cd "$dest"
  prompt="$prompt

Another session read the code first and wrote this brief for you:

$brief"
fi
if [ -n "$mode3" ]; then
  hroot="$HOME/.claude/model-router/handoff"; m="${out%.json}"
  claude -p "$prompt" --model opus --effort medium --permission-mode auto --output-format json > "$out" &
  lead=$!
  # Wait for both saved prompts, then 10 seconds more for the rest of the handoff's output.
  h=
  while [ -z "$h" ]; do
    alive=1; kill -0 "$lead" 2>/dev/null || alive=
    # Found by the clone its review prompt names: the folder's own name changes if Opus works from a subfolder.
    for c in "$hroot"/*; do
      [ -s "$c/haiku-prompt.md" ] && grep -qE "$dest([^A-Za-z0-9]|$)" "$c/review-prompt.md" 2>/dev/null && h="$c"
    done
    [ -n "$h" ] || [ -n "$alive" ] || { echo "HANDOFF FAILED: the session ended without one"; exit 6; }
    [ -n "$h" ] || sleep 2
  done
  sleep 10
  echo "handoff $h"; echo "$h" > "$m-handoff.txt"
  # The answer file's first appearance separates the handoff from the review in the cost split.
  ( for _ in $(seq 7200); do [ -s "$h/haiku-answer.md" ] && { date +%s.%N > "$m-answer-time.txt"; break; }; sleep 0.5; done ) &
  watch=$!
  echo "== t${task}-${run}${tag} haiku"
  claude -p "$(cat "$h/haiku-prompt.md")" --model haiku --effort medium --permission-mode auto --output-format json \
    --disallowedTools Agent,Skill --add-dir "$h" < /dev/null > "$m-haiku.json" || echo "haiku exit $?"
  summary "$m-haiku.json"
  if [ ! -s "$h/haiku-answer.md" ]; then
    # Same step as the skill's own API run: save Haiku's final answer for the review.
    echo "ANSWER FILE WRITTEN BY THE RUNNER"
    python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("result") or "")' "$m-haiku.json" > "$h/haiku-answer.md"
  fi
  if kill -0 "$lead" 2>/dev/null; then
    wait "$lead" || echo "lead exit $?"
  elif [ "$out" -nt "$h/haiku-answer.md" ]; then
    # The lead ended after Haiku saved its answer, so it has reviewed already. Haiku's session just stayed open longer.
    echo "LEAD DONE BEFORE HAIKU'S SESSION CLOSED"
  else
    # The lead ended before Haiku did, so nobody is waiting: continue it with the skill's own line.
    echo "LEAD RESUMED BY THE RUNNER"
    sid="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["session_id"])' "$out")"
    claude -p "Follow $h/review-prompt.md" --resume "$sid" --model opus --effort medium --permission-mode auto \
      --output-format json < /dev/null > "$m-resume.json"
    summary "$m-resume.json"
  fi
  wait "$watch" || true
  cp -r "$h" "$m-handoff"
else
  claude -p "$prompt" --model "$model" --effort "$effort" --permission-mode auto --output-format json "${extra[@]}" > "$out"
fi
summary "$out"

if [ -n "$review" ]; then
  # Keep step 1's work as a patch (new files included) so it can also be scored on its own.
  git add -A -N
  git diff --binary "$base" > "${out%.json}-step1.patch"
  git reset -q
  last="$out"
  # RL only: Haiku review rounds before the Opus review, each with R's prompt and the previous answer.
  for i in $(seq 1 "$hloop"); do
    answer="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("result") or "(no final answer)")' "$last")"
    rprompt="Another session was given the task below and has finished working on it in this directory. It started from commit $base. Review its work: check its changes against that commit (git status, git diff $base) and its final answer, against what the task asks. Fix anything that is wrong or missing, then give your own final answer to the task.

Task:
$prompt

The other session's final answer:
$answer"
    echo "== t${task}-${run}${tag} Haiku review $i"
    claude -p "$rprompt" --model haiku --effort medium --permission-mode auto --output-format json \
      --disallowedTools Agent,Skill > "${out%.json}-hr$i.json"
    summary "${out%.json}-hr$i.json"
    git add -A -N; git diff --binary "$base" > "${out%.json}-hr$i.patch"; git reset -q
    last="${out%.json}-hr$i.json"
  done
  answer="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("result") or "(no final answer)")' "$last")"
  rprompt="Another session was given the task below and has finished working on it in this directory. It started from commit $base. Review its work: check its changes against that commit (git status, git diff $base) and its final answer, against what the task asks. Fix anything that is wrong or missing, then give your own final answer to the task.

Task:
$prompt

The other session's final answer:
$answer"
  echo "== t${task}-${run}${tag} review step (opus)"
  claude -p "$rprompt" --model opus --effort medium --permission-mode auto --output-format json \
    --disallowedTools Agent,Skill > "${out%.json}-review.json"
  summary "${out%.json}-review.json"
  # The final state as a patch too, so the Opus review's own changes can be measured.
  git add -A -N; git diff --binary "$base" > "${out%.json}-final.patch"; git reset -q
fi

if [ -n "$plan" ]; then
  # Split PLAN.md into shared rules (before the first chunk heading) and chunks; at most 10 run.
  pdir="${out%.json}-plan"; mkdir -p "$pdir"
  [ -f PLAN.md ] && cp PLAN.md "$pdir/PLAN-as-written.md"
  n="$(python3 - "$dest/PLAN.md" "$pdir" <<'EOF'
import re, sys, os
path, pdir = sys.argv[1], sys.argv[2]
if not os.path.isfile(path):
    print(0); sys.exit()
text = open(path).read()
parts = re.split(r'(?m)^(?=#{2,3} Chunk \d+\b)', text)
shared, chunks = parts[0].strip(), [c.strip() for c in parts[1:]]
open(os.path.join(pdir, "shared.md"), "w").write(shared + "\n")
for i, c in enumerate(chunks[:10], 1):
    open(os.path.join(pdir, f"chunk{i}.md"), "w").write(c + "\n")
print(f"{min(len(chunks), 10)} {len(chunks)}")
EOF
)"
  set -- $n; nrun="${1:-0}"; nall="${2:-0}"
  echo "== plan: $nall chunks${nall:+ (running $nrun)}"
  [ "$nrun" -gt 0 ] || echo "PLAN FAILED: no PLAN.md or no chunk headings"
  for i in $(seq 1 "$nrun"); do
    hd="$pdir/handoff-$i"; mkdir -p "$hd"
    b="$(git stash create)"; b="${b:-$(git rev-parse HEAD)}"
    git ls-files --others --exclude-standard > "$hd/untracked-at-start.txt"
    chunk="$(cat "$pdir/shared.md"; echo; cat "$pdir/chunk$i.md")"
    hprompt="Do chunk $i of PLAN.md in this repository. Earlier chunks are already done. Read the plan's shared rules and chunk $i below, and do only that chunk. When you're done, run the chunk's Done check. Leave your changes uncommitted. Then give your final answer: what you changed, how you tested it, and anything you didn't do.

$chunk"
    echo "== chunk $i: haiku"
    claude -p "$hprompt" --model haiku --effort medium --permission-mode auto --output-format json \
      --disallowedTools Agent,Skill > "${out%.json}-c$i-haiku.json"
    summary "${out%.json}-c$i-haiku.json"
    python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("result") or "")' \
      "${out%.json}-c$i-haiku.json" > "$hd/haiku-answer.md"
    [ -s "$hd/haiku-answer.md" ] || rm -f "$hd/haiku-answer.md"
    git add -A -N; git diff --binary "$b" > "${out%.json}-c$i-haiku.patch"; git reset -q
    # The skill's review prompt as it was for v5 Part 3 (now in mode3.md, with a line about running the tests), filled in.
    rprompt="Another session was given the task below and has finished working on it in $dest. It started from $b: a commit or, if the user had uncommitted changes, a snapshot that includes them, so those changes aren't its work. Files that were already untracked then are listed in $hd/untracked-at-start.txt; they aren't its work either. Its final answer is in $hd/haiku-answer.md; if that file is missing, review from the diff alone. Review its work: check its changes against that starting point (git status, git diff $b) and its final answer, against what the task asks. Fix anything that is wrong or missing, then give your own final answer to the task.

Task:
$chunk"
    echo "== chunk $i: opus review"
    claude -p "$rprompt" --model opus --effort medium --permission-mode auto --output-format json \
      --disallowedTools Agent,Skill > "${out%.json}-c$i-review.json"
    summary "${out%.json}-c$i-review.json"
    git add -A -N; git diff --binary "$b" > "${out%.json}-c$i-final.patch"; git reset -q
  done
fi

# Long answers often land in the child session's scratchpad under /tmp, which a reboot wipes.
# Keep a copy next to the run JSON.
scratch="/tmp/claude-$(id -u)/$(echo "$dest" | tr '/' '-')"
if compgen -G "$scratch/*/scratchpad/*" > /dev/null; then
  mkdir -p "${out%.json}-scratch"
  cp -r "$scratch"/*/scratchpad/. "${out%.json}-scratch/"
  echo "  scratchpad copied to ${out%.json}-scratch/"
fi
