"""Render one simple bar chart per v4 experiment (for posts), then screenshot them with headless Firefox.

Usage:
  python3 scripts/make_reddit_charts.py OUT_DIR [CHART ...]

Same fonts, colours and footer as make_charts.py, but a squarer, phone-friendly layout: one row per setup,
one bar column per measure, values printed on the bars, cost split per model. Numbers are the published
means from docs/v4-results.md.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from make_charts import COLORS, FOOT  # noqa: E402

W, H = 2400, 1800
INK = {"real": "#3d4a5c", "false": "#c2407f", "care": "#3d4a5c", "pass": "#5b6b80", "time": "#9aa3ad"}


def esc(s):
    return html.escape(s)


CSS = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #fbfaf8; }}
body {{ font-family: 'Noto Sans', 'DejaVu Sans', sans-serif; color: #111; width: {W}px; height: var(--h);
       padding: 110px 120px 0; position: relative; }}
h1 {{ font-size: 76px; font-weight: 700; letter-spacing: -1px; line-height: 1.12; }}
.sub {{ font-size: 40px; color: #555; margin-top: 22px; }}
.grid {{ display: grid; align-items: center; column-gap: 50px; margin-top: 70px; }}
.hd {{ font-size: 36px; color: #666; padding-bottom: 18px; border-bottom: 3px solid #ddd; align-self: stretch;
        display: flex; align-items: flex-end; white-space: nowrap; }}
.hd b {{ color: #111; }}
.grp {{ grid-column: 1 / -1; font-size: 40px; font-weight: 700; color: #555; padding-top: 34px; }}
.nm {{ font-size: 44px; font-weight: 700; line-height: 1.15; padding: 26px 0; }}
.nm small {{ display: block; font-size: 32px; font-weight: 400; color: #777; margin-top: 6px; }}
.cell {{ display: flex; align-items: center; gap: 20px; font-size: 44px; font-weight: 700; white-space: nowrap; }}
.cell i {{ display: block; height: 62px; border-radius: 8px; flex: none; }}
.stack {{ display: flex; flex: none; }}
.stack i:first-child {{ border-radius: 8px 0 0 8px; }}
.stack i:last-child {{ border-radius: 0 8px 8px 0; }}
.stack i:only-child {{ border-radius: 8px; }}
.cell small {{ font-size: 30px; font-weight: 400; color: #777; }}
.key {{ margin-top: 54px; font-size: 34px; color: #555; display: flex; gap: 50px; align-items: center; }}
.key span {{ display: inline-flex; align-items: center; gap: 14px; }}
.key i {{ display: inline-block; width: 40px; height: 40px; border-radius: 6px; }}
.take {{ margin-top: 46px; font-size: 44px; line-height: 1.35; }}
.foot {{ position: absolute; left: 120px; right: 120px; bottom: 70px; padding-top: 30px; border-top: 3px solid #ddd;
         color: #777; font-size: 27px; display: flex; justify-content: space-between; gap: 40px; white-space: nowrap; }}
"""


def bar(value, top, width, color, label, note=""):
    w = max(6, round(width * value / top)) if value else 0
    n = f"<small>{esc(note)}</small>" if note else ""
    return f'<div class="cell"><i style="width:{w}px;background:{color}"></i>{esc(label)}{n}</div>'


def cost_bar(split, top, width, total=None):
    total = total if total is not None else sum(c for _, c in split)
    segs = "".join(f'<i style="width:{max(8, round(width * c / top))}px;background:{COLORS[m]}"></i>' for m, c in split)
    return f'<div class="cell"><span class="stack">{segs}</span>${total:.2f}</div>'


def chart(title, sub, metrics, rows, take, foot, name_w=560, bar_w=330, h=1300):
    """metrics: [(header, key, kind)] kind in real/false/care/pass/time or "cost".
    rows: dicts with name, small, values per key; cost key holds [(model, $)]; a row {"group": text} starts a group."""
    cols = f"{name_w}px " + " ".join("1fr" for _ in metrics)
    out = [f'<div class="grid" style="grid-template-columns:{cols}"><div class="hd"></div>']
    out += [f'<div class="hd">{h}</div>' for h, _, _ in metrics]
    tops = {}
    for _, k, kind in metrics:
        vals = [sum(c for _, c in r[k]) if kind == "cost" else r[k][0] for r in rows if k in r]
        tops[k] = max(vals)
    for r in rows:
        if "group" in r:
            out.append(f'<div class="grp">{esc(r["group"])}</div>')
            continue
        small = f"<small>{esc(r['small'])}</small>" if r.get("small") else ""
        out.append(f'<div class="nm">{esc(r["name"])}{small}</div>')
        for _, k, kind in metrics:
            if kind == "cost":
                out.append(cost_bar(r[k], tops[k], bar_w, r.get("total")))
            else:
                v, label, *note = r[k]
                out.append(bar(v, tops[k], bar_w, INK[kind], label, note[0] if note else ""))
    out.append("</div>")
    models = sorted({m for r in rows for _, k, kind in metrics if kind == "cost" and k in r for m, _ in r[k]},
                    key=["opus", "haiku"].index)
    key = "".join(f'<span><i style="background:{COLORS[m]}"></i>{m.capitalize()} cost</span>' for m in models)
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body style="--h:{h}px">
<h1>{esc(title)}</h1><div class="sub">{esc(sub)}</div>
{''.join(out)}
<div class="key">{key}</div>
<div class="take">{take}</div>
<div class="foot"><span>{esc(foot)}</span><span>{esc(FOOT)}</span></div>
</body></html>"""


DOC = [("Real errors found ↑", "real", "real"), ("False claims ↓", "false", "false"), ("Cost per run", "cost", "cost")]
FOOT43 = "API list prices · judged blind by Claude Opus · 5 runs per setup"
BASE = {"name": "Opus lead + 16 Haiku helpers", "small": "baseline", "real": (85, "85"), "false": (5.4, "5.4"),
        "cost": [("opus", 1.85), ("haiku", 0.38)], "total": 2.24}

CHARTS = {
    "1-check-step": chart(
        "A check step found a bit more, cost a lot more",
        "85-page docs check on buildbot · v4 Part 1 · fresh verifiers re-check every helper claim",
        DOC, [
            BASE,
            {"name": "+ 16 Haiku verifiers", "real": (92, "92"), "false": (6.4, "6.4"),
             "cost": [("opus", 2.76), ("haiku", 0.45)], "total": 3.21},
            {"name": "+ 16 Opus verifiers", "real": (97, "97"), "false": (6.2, "6.2"),
             "cost": [("opus", 8.17), ("haiku", 0.36)]},
        ],
        "<b>False claims didn't drop.</b> 8-14% more real errors, for 1.4x to 3.8x the cost.", FOOT43),
    "2-no-opus": chart(
        "Haiku all the way came close, for a quarter of the cost",
        "85-page docs check on buildbot · v4 Part 1 · a Haiku lead instead of Opus",
        DOC, [
            BASE,
            {"name": "Haiku lead + 16 Haiku helpers", "small": "no Opus", "real": (82, "82"), "false": (9.4, "9.4"),
             "cost": [("haiku", 0.33)]},
            {"name": "+ 16 Haiku verifiers", "small": "no Opus", "real": (77, "77"), "false": (6.4, "6.4"),
             "cost": [("haiku", 0.51)]},
        ],
        "<b>Haiku with Haiku verifiers:</b> 90% of the real errors, about the same false claims, $0.51 vs $2.24.", FOOT43),
    "3-merge-sentence": chart(
        "One merge sentence: a big cut, then a small one",
        "Fresh Opus merge of the same 16 saved Haiku reports · \"drop what you can't confirm\" · v4 Parts 1c and 5",
        DOC, [
            {"group": "buildbot docs, 85 pages · 5 runs"},
            {"name": "Standard merge", "real": (107, "107"), "false": (9.4, "9.4"), "cost": [("opus", 2.01), ("haiku", 0.38)]},
            {"name": "+ the sentence", "real": (99, "99"), "false": (1.4, "1.4"), "cost": [("opus", 2.54), ("haiku", 0.38)]},
            {"group": "beets plugin docs, 80 pages · 4 runs"},
            {"name": "Standard merge", "real": (52.5, "53"), "false": (8.0, "8.0"), "cost": [("opus", 2.09), ("haiku", 0.38)], "total": 2.47},
            {"name": "+ the sentence", "real": (48.5, "49"), "false": (5.8, "5.8"), "cost": [("opus", 2.22), ("haiku", 0.38)]},
        ],
        "<b>False claims −85% on buildbot, −28% on beets.</b> On beets, many claims left were true but didn't count: options the docs leave out.",
        "API list prices · judged blind by Claude Opus · cost includes the helpers", h=1500),
    "4-opus-team": chart(
        "A small Opus team: the cleanest list, but thin",
        "85-page docs check on buildbot · v4 Part 3 · Opus lead + 3 Opus helpers at low effort",
        DOC, [
            BASE,
            {"name": "Opus lead + 3 Opus helpers", "small": "low effort", "real": (33, "33"), "false": (0.4, "0.4"),
             "cost": [("opus", 3.75)]},
            {"name": "Opus alone", "small": "earlier runs, re-scored", "real": (38.5, "37 and 40", "2 runs"),
             "false": (0, "–"), "cost": [("opus", 4.81)]},
        ],
        "<b>0.4 false claims per run, but 33 real errors against 85,</b> at 1.7x the cost.",
        "API list prices · judged blind by Claude Opus · 5 runs per setup (Opus alone: 2)", h=1420),
    "5-review-loop": chart(
        "Haiku reviewing Haiku didn't pay",
        "4 coding tasks on buildbot · v4 Part 4 · Haiku codes, then one Opus review · per round of the 4 tasks",
        [("Care points ↑", "care", "care"), ("All tests pass ↑", "pass", "pass"),
         ("Cost per round", "cost", "cost"), ("Time per round", "time", "time")], [
            {"name": "Haiku, then Opus review", "care": (26, "26 of 30"), "pass": (13, "13 of 15"),
             "cost": [("opus", 1.20), ("haiku", 0.36)], "time": (15.3, "15 min")},
            {"name": "+ 2 Haiku reviews first", "small": "then the same Opus review", "care": (24, "24 of 30"),
             "pass": (11, "11 of 15"), "cost": [("opus", 1.06), ("haiku", 0.25)], "total": 1.31, "time": (35.6, "36 min")},
        ],
        "<b>16% cheaper, 2.4x slower, and worse.</b> In 3 of 20 runs a Haiku review broke a working design, and Opus kept it.",
        "API list prices · care judged blind by Claude Opus · 5 runs per task and setup", name_w=500, bar_w=170, h=1260),
}


HEIGHTS = {"2-no-opus": 1420, "3-merge-sentence": 1500, "4-opus-team": 1420, "5-review-loop": 1260}


def main():
    out_dir = Path(sys.argv[1]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    names = sys.argv[2:] or list(CHARTS)
    for n in CHARTS:
        HEIGHTS.setdefault(n, 1300)
    with tempfile.TemporaryDirectory() as work:
        for name in names:
            src = Path(work) / f"{name}.html"
            # the page height (CSS --h) always matches the window, so the footer sits at the bottom
            src.write_text(re.sub(r"--h:\d+px", f"--h:{HEIGHTS[name]}px", CHARTS[name]), encoding="utf-8")
            prof = Path(work) / f"profile-{name}"
            prof.mkdir()
            subprocess.run(["firefox", "--headless", "--no-remote", "--profile", str(prof),
                            "--screenshot", str(out_dir / f"{name}.png"), f"--window-size={W},{HEIGHTS[name]}", src.as_uri()],
                           check=True, capture_output=True, timeout=120)
            print(name, "done")


if __name__ == "__main__":
    main()
