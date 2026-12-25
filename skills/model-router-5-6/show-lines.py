#!/usr/bin/env python3
"""Print only the few lines needed to check a finding. Run it from the project's root folder:

    python3 show-lines.py docs/page.rst:12 src/mod.py:340 src/mod.py:80-95 src/other.py:60+

file:LINE   a doc line with 2 lines before and after, or a code line with 2 before and 5 after
file:A-B    the first lines of that range, at most 8
file:LINE+  25 lines around it, for a finding that's still undecided (at most 15 of these per call)

A short path is fine if only one file in the project ends with it. Lines that overlap are printed once.
It only reads files inside the current folder, no hidden files and no key files, and stops at 27,000 characters."""
import os
import re
import sys

DOCS = (".rst", ".md", ".txt", ".adoc", ".html")
SKIP = {"node_modules", "venv", "__pycache__"}
MAX_CHARS, MAX_LINE, MAX_WIDE = 27000, 200, 15
root = os.path.realpath(os.getcwd())
everything = None


def all_files():
    found = []
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP and not d.startswith(".")]
        found += [os.path.join(folder, f) for f in files]
    return found


def find(path):
    """The file inside the project and None, or None and what's wrong."""
    global everything
    if path.startswith("./"):
        path = path[2:]
    full = os.path.realpath(os.path.join(root, path))
    if not os.path.isfile(full):
        if everything is None:
            everything = all_files()
        hits = [f for f in everything if f.endswith("/" + path.lstrip("/"))]
        if not hits:
            return None, "no such file"
        if len(hits) > 1:
            return None, "several files match: " + ", ".join(os.path.relpath(h, root) for h in sorted(hits)[:4])
        full = os.path.realpath(hits[0])
    if not full.startswith(root + os.sep):
        return None, "outside this folder, not shown"
    if any(part.startswith(".") for part in os.path.relpath(full, root).split(os.sep)) or full.endswith((".pem", ".key")):
        return None, "a hidden or key file, not shown"
    return full, None


def main(args):
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    want, asked, order, notes, wide = {}, {}, [], [], 0
    for a in args:
        m = re.fullmatch(r"(.+?):(\d+)(?:-(\d+))?(\+)?", a)
        if not m:
            notes.append(f"{a}: not file:line")
            continue
        path, first, last, plus = m[1], int(m[2]), int(m[3] or m[2]), m[4]
        full, problem = find(path)
        if problem:
            notes.append(f"{a}: {problem}")
            continue
        wide += bool(plus)
        if plus and wide <= MAX_WIDE:
            middle = (first + last) // 2
            lo, hi = middle - 12, middle + 12
        elif last > first:
            lo, hi = first, min(last, first + 7)
        elif full.endswith(DOCS):
            lo, hi = first - 2, first + 2
        else:
            lo, hi = first - 2, first + 5
        if full not in want:
            want[full] = set()
            order.append(full)
        want[full].update(range(max(1, lo), hi + 1))
        asked[full] = max(asked.get(full, 0), first)
    if wide > MAX_WIDE:
        notes.append(f"only the first {MAX_WIDE} of {wide} wide ones were shown wide")
    size, left = 0, []
    for full in order:
        name = os.path.relpath(full, root)
        with open(full, errors="replace") as f:
            lines = f.read().splitlines()
        out, before = [f"## {name}"], None
        if asked[full] > len(lines):
            notes.append(f"{name}: has only {len(lines)} lines, not {asked[full]}")
        for n in sorted(want[full]):
            if n > len(lines):
                break
            if before is not None and n > before + 1:
                out.append("--")
            out.append(f"{n} {lines[n - 1].rstrip()[:MAX_LINE]}")
            before = n
        text = "\n".join(out)
        if size and size + len(text) > MAX_CHARS:
            left.append(name)
            continue
        print(text[:MAX_CHARS])
        size += len(text) + 1
    if left:
        notes.append("NOT SHOWN, too much for one call, ask again for: " + ", ".join(left))
    if notes:
        print("\nNotes:\n" + "\n".join(notes))


main(sys.argv[1:])
