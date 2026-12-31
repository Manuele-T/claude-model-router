"""Render the README charts as HTML pages, then screenshot them with headless Firefox.

Usage:
  python3 scripts/make_charts.py OUT_DIR [CHART ...]

CHART is one of the keys in CHARTS (default: all). Needs Firefox and the Noto Sans font.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# Checked for colour-blind separation; every bar is also labelled by name.
COLORS = {"opus": "#2b7bd6", "natural": "#c2407f", "routed": "#ea6a36", "haiku": "#2e9e6b", "solo": "#b8860b", "sonnet": "#7a4fbf"}
FOOT = "github.com/Manuele-T/claude-model-router · costs corrected 2026-12-13"
WIDTH = 3000

CSS = f"""
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ background: #fbfaf8; }}
body {{ font-family: 'Noto Sans', 'DejaVu Sans', sans-serif; color: #111; width: {WIDTH}px; padding: 160px 160px 120px; }}
h1 {{ font-size: 88px; font-weight: 700; letter-spacing: -1px; line-height: 1.15; }}
.sub {{ font-size: 46px; color: #555; margin-top: 28px; }}
h2 {{ font-size: 54px; font-weight: 700; margin-top: 150px; }}
h2 span {{ font-size: 44px; font-weight: 400; color: #555; }}
.thead, .row {{ display: grid; grid-template-columns: 380px 600px 700px 1fr 250px; align-items: center; column-gap: 30px; }}
.thead {{ white-space: nowrap; color: #777; font-size: 36px; margin-top: 56px; padding-bottom: 26px; border-bottom: 2px solid #ddd; }}
.thead div:last-child, .row .d {{ text-align: right; }}
.row {{ min-height: 172px; border-bottom: 2px solid #ddd; padding: 24px 0; }}
.row .n {{ font-size: 46px; font-weight: 700; }}
.row .m, .row .q {{ font-size: 42px; color: #444; line-height: 1.35; }}
.row .q small {{ display: block; font-size: 32px; color: #777; margin: 2px 0 10px; }}
.row .m small {{ display: block; font-size: 32px; color: #777; margin-top: 8px; }}
.row .q b {{ color: #111; }}
.bar {{ display: flex; align-items: center; gap: 26px; font-size: 42px; color: #444; }}
.bar i {{ display: block; height: 44px; border-radius: 6px; }}
.row .d {{ font-size: 54px; font-weight: 700; }}
.row .d.good {{ color: #1f7a4f; }}
.expl {{ margin-top: 110px; }}
.expl h3 {{ font-size: 46px; font-weight: 700; margin-bottom: 26px; }}
.expl p {{ font-size: 38px; color: #444; line-height: 1.5; margin-bottom: 18px; }}
.box {{ background: #f1efec; border-radius: 26px; padding: 64px 64px 50px; margin-top: 110px; }}
.box h3 {{ font-size: 52px; font-weight: 700; margin-bottom: 34px; }}
.box .l {{ display: grid; grid-template-columns: 760px 600px 80px 1fr; font-size: 44px; color: #444; margin-bottom: 26px; }}
.box .l b {{ color: #111; }}
.foot {{ margin-top: 110px; padding-top: 50px; border-top: 2px solid #ddd; color: #777; font-size: 36px; line-height: 1.9; }}
.depth {{ grid-template-columns: 390px 400px 360px 630px 410px 340px; }}
.bar small {{ display: block; font-size: 32px; color: #777; margin-top: 2px; }}
.thead.depth div:last-child {{ text-align: left; }}
.thead.t, .row.t {{ grid-template-columns: 330px 470px 700px 1fr 270px 330px; }}
.thead.t div:last-child {{ text-align: left; }}
.thead.t div:nth-child(5) {{ text-align: right; }}
.thead.f, .row.f {{ grid-template-columns: 330px 640px 830px 260px 260px 1fr; }}
.thead.f div:last-child {{ text-align: left; }}
.row.f .bar span {{ position: relative; display: block; width: 480px; height: 44px; border-radius: 6px; background: #e6e3de; flex: none; }}
.bar.tm {{ white-space: nowrap; }}
.bar.tm i {{ opacity: 0.55; flex: none; }}
.bar .stack {{ display: flex; flex: none; }}
small.sl {{ display: block; font-size: 32px; color: #777; margin-top: 10px; white-space: nowrap; }}
.bar .stack i {{ border-radius: 0; }}
.bar .stack i:first-child {{ border-radius: 6px 0 0 6px; }}
.bar .stack i:last-child {{ border-radius: 0 6px 6px 0; }}
.bar .stack i:only-child {{ border-radius: 6px; }}
.thead.e, .row.e {{ grid-template-columns: 760px 960px 1fr; }}
.thead.e {{ font-size: 42px; }}
.thead.e div:last-child {{ text-align: left; }}
.row.e {{ min-height: 190px; padding: 30px 0; }}
.row.e.pick {{ background: #f1efec; border-radius: 16px; margin: 0 -40px; padding: 30px 40px; }}
.row.e .n {{ font-size: 56px; line-height: 1.2; }}
.row.e .n small {{ display: block; font-size: 40px; font-weight: 400; color: #666; margin-top: 6px; }}
.row.e .bar {{ font-size: 56px; font-weight: 700; color: #111; }}
.row.e .bar i {{ height: 52px; }}
.row.e .bar .stack {{ gap: 4px; }}
.row.e small.sl {{ font-size: 40px; color: #555; }}
.key {{ display: flex; gap: 70px; margin-top: 60px; font-size: 42px; color: #444; align-items: center; }}
.key span {{ display: flex; align-items: center; gap: 18px; }}
.key i {{ display: block; width: 44px; height: 44px; border-radius: 6px; }}
.panels {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 140px; }}
.panel h2 {{ margin-top: 120px; padding-bottom: 26px; border-bottom: 2px solid #ddd; }}
.panel h2 span {{ display: block; font-size: 40px; margin-top: 8px; }}
.pr {{ display: grid; grid-template-columns: 330px 1fr; align-items: center; min-height: 110px; font-size: 48px; }}
.pr .bar, .br .bar {{ font-size: 50px; font-weight: 700; color: #111; white-space: nowrap; }}
.pr .bar i {{ height: 56px; flex: none; }}
.br {{ display: grid; column-gap: 40px; align-items: center; min-height: 170px; border-bottom: 2px solid #ddd; padding: 22px 0; font-size: 50px; }}
.br.h {{ min-height: 0; font-size: 42px; color: #777; padding: 40px 0 24px; }}
.br b {{ font-size: 54px; }}
.br small {{ display: block; font-size: 40px; color: #555; margin-top: 6px; }}
.br .bar i {{ height: 48px; flex: none; }}
.br .bar + .bar {{ margin-top: 10px; }}
.br .bar small {{ font-weight: 400; margin: 0; }}
.dots {{ display: flex; gap: 16px; align-items: center; }}
.dots i {{ width: 46px; height: 46px; border-radius: 50%; border: 6px solid #4a4a4a; }}
.dots i.y {{ background: #4a4a4a; }}
"""


def esc(s):
    return html.escape(s)


def section(title, note, rows, base="forced Opus", cost_label="Est. API cost", time_label="Wall time per run", scale=None,
            quality_label="Quality (higher is better)"):
    """If every row has "time" (minutes), the section gets a wall-time column.
    A row with "split" [(model, cost), ...] draws one bar segment per model (COLORS key) and lists them under the bar.
    scale (pixels per dollar) puts several sections on one bar scale."""
    top = max(r["cost"] for r in rows)
    timed = all("time" in r for r in rows)
    t = " t" if timed else ""
    top_t = max(r["time"] for r in rows) if timed else 0
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="thead{t}"><div>Run</div><div>Models used</div><div>{esc(quality_label)}</div>'
           f'<div>{esc(cost_label)}</div><div>vs {esc(base)}</div>'
           + (f"<div>{esc(time_label)}</div>" if timed else "") + "</div>"]
    for r in rows:
        width = int(scale * r["cost"]) if scale else int((250 if timed else 440) * r["cost"] / top)
        small = f"<small>{esc(r['small'])}</small>" if r.get("small") else ""
        delta = r.get("delta", "–")
        cls = "d good" if delta.startswith("−") else "d"
        parts = []
        for x in r.get("quality", []):
            m = re.match(r"(.*) \((\d+) combined\)$", x)
            parts.append(f"{esc(m.group(1))}<small>{m.group(2)} combined</small>" if m else esc(x) + "<br>")
        quality = "".join(parts)
        out.append(
            f'<div class="row{t}"><div class="n">{esc(r["name"])}</div>'
            f'<div class="m">{esc(r["models"])}{small}</div>'
            f'<div class="q">{quality}</div>'
            + (cost_bar(r, width) if r.get("split") else
               f'<div class="bar"><i style="width:{width}px;background:{COLORS[r["kind"]]}"></i>${r["cost"]:.2f}</div>')
            + f'<div class="{cls}">{esc(delta)}</div>'
            + (f'<div class="bar tm"><i style="width:{int(130 * r["time"] / top_t)}px;background:{COLORS[r["kind"]]}"></i>'
               f'~{r["time"]:.0f} min</div>' if timed else "")
            + "</div>")
    return "\n".join(out)


def cost_bar(r, width):
    """Stacked cost bar: one segment per model, widths summing to the row's bar width."""
    total = sum(c for _, c in r["split"])
    segs = "".join(f'<i style="width:{max(4, round(width * c / total))}px;background:{COLORS[m]}"></i>' for m, c in r["split"])
    label = r.get("split_label") or (" + ".join(f"{m.capitalize()} ${c:.2f}" for m, c in r["split"]) if len(r["split"]) > 1 else "")
    small = f'<small class="sl">{esc(label)}</small>' if label else ""
    return f'<div><div class="bar"><span class="stack">{segs}</span>${r["cost"]:.2f}</div>{small}</div>'


def depth_section(title, note, rows, read_max=1450, written_max=212.5, cost_max=10.27):
    """Two bar columns, read and written, each on one scale shared by every section of the chart."""
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           '<div class="thead depth"><div>Run</div><div>Models used</div><div>Real errors found</div>'
           "<div>Tool output read, per run</div><div>Tokens written, per run</div><div>Est. API cost</div></div>"]
    for r in rows:
        read_mean = sum(r["read"]) / 2
        written_mean = sum(r["written"]) / 2
        small = f"<small>{esc(r['small'])}</small>" if r.get("small") else ""
        color = COLORS[r["kind"]]
        lo, hi = sorted(r["written"])
        out.append(
            f'<div class="row depth"><div class="n">{esc(r["name"])}</div>'
            f'<div class="m">{esc(r["models"])}{small}</div>'
            f'<div class="q">{esc(r["errors"])}<small>{r["combined"]} combined</small></div>'
            f'<div class="bar"><i style="width:{int(340 * read_mean / read_max)}px;background:{color}"></i>'
            f'{min(r["read"]):,}-{max(r["read"]):,}k</div>'
            f'<div class="bar"><i style="width:{int(200 * written_mean / written_max)}px;background:{color}"></i>'
            f"{lo}-{hi}k</div>"
            f'<div class="bar"><i style="width:{int(170 * r["cost"] / cost_max)}px;background:{color}"></i>'
            f'<span>${r["cost"]:.2f}<small>{esc(r.get("delta", "baseline"))}</small></span></div></div>')
    return "\n".join(out)


def finds_section(title, note, rows, label):
    """One bar per prompt: the share of planted bugs found, on a grey track that marks "found every time"."""
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="thead f"><div>Prompt</div><div>What it adds</div><div>{esc(label)}</div>'
           "<div>False claims</div><div>Est. API cost</div><div>Typical time</div></div>"]
    for r in rows:
        out.append(
            f'<div class="row f"><div class="n">{esc(r["name"])}</div><div class="m">{esc(r["adds"])}</div>'
            f'<div class="bar"><span><i style="width:{round(480 * r["share"])}px;background:{COLORS["haiku"]}"></i></span>{esc(r["found"])}</div>'
            f'<div class="m">{esc(r["false"])}</div><div class="m">{esc(r["cost"])}</div><div class="m">{esc(r["time"])}</div></div>')
    return "\n".join(out)


def errors_section(title, note, rows, errors_max=169.0, cost_max=7.24, full=600):
    """Two bar columns, real errors (clear part dark, minor part light) and cost (one part per model), each on one scale for all sections."""
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           '<div class="thead e"><div>Setup</div><div>Real errors found (more is better)</div><div>Est. API cost (less is better)</div></div>']
    for r in rows:
        clear, minor = (round(full * x / errors_max) for x in (r["clear"], r["real"] - r["clear"]))
        cost = "".join(f'<i style="width:{round(full * c / cost_max)}px;background:{DOCS56[m]}"></i>' for m, c in r["split"])
        label = " + ".join(f"{m.capitalize()} ${c:.2f}" for m, c in r["split"]) if len(r["split"]) > 1 else f"all {r['split'][0][0].capitalize()}"
        out.append(
            f'<div class="row e{" pick" if r.get("pick") else ""}"><div class="n">{esc(r["name"])}<small>{esc(r["small"])}</small></div>'
            f'<div><div class="bar"><span class="stack"><i style="width:{clear}px;background:{DOCS56["clear"]}"></i>'
            f'<i style="width:{minor}px;background:{DOCS56["minor"]}"></i></span>{r["real"]:.0f}</div>'
            f'<small class="sl">{r["clear"]:.0f} clear · {r["false"]:.1f} wrong claims</small></div>'
            f'<div><div class="bar"><span class="stack">{cost}</span>${r["cost"]:.2f}</div><small class="sl">{esc(label)}</small></div></div>')
    return "\n".join(out)


def page(title, subtitle, sections, explanation, checker, foot_note, expl_title="What the quality column measures", foot=FOOT):
    expl = (f'<div class="expl"><h3>{esc(expl_title)}</h3>'
            + "".join(f"<p>{x}</p>" for x in explanation) + "</div>")
    lines = "".join(
        f'<div class="l"><div>{esc(a)}</div><div>estimated {esc(b)} saved</div><div>→</div><b>{esc(c)}</b></div>'
        for a, b, c in checker)
    box = f'<div class="box"><h3>The checker’s savings estimate vs reality</h3>{lines}</div>' if checker else ""
    return (f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
            f"<h1>{esc(title)}</h1><div class='sub'>{esc(subtitle)}</div>"
            + "".join(sections) + expl + box
            + f"<div class='foot'>{esc(foot_note)}<br>{foot}</div></body></html>")


OPUS = {"name": "Opus only, forced", "models": "Opus, no subagents", "small": "told not to delegate", "kind": "opus"}
NAT = {"name": "Opus only, spontaneous", "models": "Opus, no subagents", "small": "could delegate, never did", "kind": "natural"}
LEGEND = "Forced = Opus told no routing · Spontaneous = plain Claude Code, no skill (it never delegated) · Skill-routed = the skill picks Opus's helpers · Forced Haiku = every helper on Haiku · API list prices as a proxy for subscription usage"

V2_OPUS = {"name": "Opus alone", "models": "Opus, no subagents", "small": "subagents blocked", "kind": "opus"}
V2_FREE = {"name": "Free Opus", "models": "Opus, no subagents", "small": "could delegate, never did", "kind": "natural"}
V2_SKILL = {"name": "Skill-routed", "models": "Opus + Sonnet and Haiku", "small": "my skill picks the helpers", "kind": "routed"}
V2_OH = {"name": "Opus plus Haiku", "models": "Opus + Haiku", "small": "Opus plans and reviews", "kind": "haiku"}
V2_H = {"name": "Haiku alone", "models": "Haiku, no Opus", "kind": "solo"}
V2_S = {"name": "Sonnet alone", "models": "Sonnet, no Opus", "kind": "sonnet"}
V2_KEY = "Costs are API list prices, a proxy for subscription usage · Mostly 2 runs per setup, so treat these as strong hints"
EXPL = "What the tasks and numbers mean"
# Colours of the 5.6 docs-check chart. Sonnet isn't purple here: next to Opus's blue it's too close for colour-blind readers.
DOCS56 = {"opus": COLORS["opus"], "haiku": COLORS["haiku"], "sonnet": COLORS["routed"], "clear": "#4a4a4a", "minor": "#b5b1ab"}
DOCS56_KEY = '<div class="key">' + "".join(f'<span><i style="background:{DOCS56[k]}"></i>{t}</span>' for k, t in (
    ("clear", "Clear errors"), ("minor", "Minor or arguable"), ("opus", "Opus 5.6"), ("haiku", "Haiku 5.5"), ("sonnet", "Sonnet 5.6"))) + "</div>"

# 5.5 is the lighter shade of the same model's colour. Every bar is also labelled by name.
VERSIONS = {"Opus 5.5": "#8ab6ea", "Opus 5.6": COLORS["opus"], "Sonnet 5.5": "#f3ae90", "Sonnet 5.6": COLORS["routed"], "Haiku 5.5": COLORS["haiku"]}
FOOT56 = "github.com/Manuele-T/claude-model-router · December 2026"


def key56(*names):
    return '<div class="key">' + "".join(f'<span><i style="background:{VERSIONS[n]}"></i>{n}</span>' for n in names) + "</div>"


def panels(items, full=640):
    """Small charts side by side, each on its own scale: (title, note, [(model, value, label), ...])."""
    out = ['<div class="panels">']
    for title, note, rows in items:
        top = max(v for _, v, _ in rows)
        out.append(f'<div class="panel"><h2>{esc(title)}<span>{esc(note)}</span></h2>' + "".join(
            f'<div class="pr"><div>{esc(m)}</div><div class="bar"><i style="width:{round(full * v / top)}px;background:{VERSIONS[m]}"></i>{esc(t)}</div></div>'
            for m, v, t in rows) + "</div>")
    return "\n".join(out) + "</div>"


def delegation_section(title, note, rows, full=1000, cost_max=6.86):
    """One stacked cost bar per setup: (version, setup, small, opus cost, haiku cost, comment)."""
    grid = 'style="grid-template-columns: 900px 1300px 1fr"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="br h" {grid}><div>Setup</div><div>Est. API cost (less is better)</div><div>Against Opus alone</div></div>']
    for version, name, small, opus, haiku, total, comment in rows:
        segs = "".join(f'<i style="width:{round(full * c / cost_max)}px;background:{VERSIONS[m]}"></i>'
                       for m, c in ((f"Opus {version}", opus), ("Haiku 5.5", haiku)) if c)
        split = f"Opus ${opus:.2f} + Haiku ${haiku:.2f}" if haiku else "all Opus"
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div>'
                   f'<div><div class="bar"><span class="stack" style="gap:4px">{segs}</span>${total:.2f}</div><small>{split}</small></div>'
                   f"<div>{esc(comment)}</div></div>")
    return "\n".join(out)


def passed_section(title, note, rows):
    """One dot per run, filled when it passed everything: (setup, small, passed, runs)."""
    grid = 'style="grid-template-columns: 900px 1fr"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="br h" {grid}><div>Setup</div><div>Runs that passed every test</div></div>']
    for name, small, ok, runs in rows:
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div><div class="dots">'
                   + '<i class="y"></i>' * ok + "<i></i>" * (runs - ok) + f'<b style="margin-left:14px">{ok} of {runs}</b></div></div>')
    return "\n".join(out)


def reading_cost_section(title, note, rows, full=600, top=257, cost_max=3.93):
    """Tokens Opus read and the cost, side by side: (version, setup, small, k tokens, change, opus cost, haiku cost, total, change)."""
    grid = 'style="grid-template-columns: 850px 830px 1fr"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="br h" {grid}><div>Setup</div><div>New tokens read by Opus itself</div><div>Est. API cost (less is better)</div></div>']
    for version, name, small, tokens, read_change, opus, haiku, total, cost_change in rows:
        lead = VERSIONS[f"Opus {version}"]
        segs = "".join(f'<i style="width:{round(full * c / cost_max)}px;background:{colour}"></i>'
                       for colour, c in ((lead, opus), (VERSIONS["Haiku 5.5"], haiku)) if c)
        read = f'<b style="font-size:40px;color:#111">{esc(read_change)}</b> than alone' if read_change else "&nbsp;"
        cost = (f'Opus ${opus:.2f} + Haiku ${haiku:.2f} · <b style="font-size:40px;color:#111">{esc(cost_change)}</b>'
                if haiku else "all Opus")
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div>'
                   f'<div><div class="bar"><i style="width:{round(full * tokens / top)}px;background:{lead}"></i>{tokens}k</div><small>{read}</small></div>'
                   f'<div><div class="bar"><span class="stack" style="gap:4px">{segs}</span>${total:.2f}</div><small>{cost}</small></div></div>')
    return "\n".join(out)


def pairs_section(title, note, rows, full=1000, cost_max=5.14):
    """Sonnet and Opus cost per job, one above the other: (job, small, sonnet cost, sonnet passed, opus cost, opus passed)."""
    grid = 'style="grid-template-columns: 1050px 1fr"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="br h" {grid}><div>Job</div><div>Est. API cost per run, and runs that passed</div></div>']
    for name, small, sc, sp, oc, op in rows:
        bars = "".join(f'<div class="bar"><i style="width:{round(full * c / cost_max)}px;background:{VERSIONS[m]}"></i>${c:.2f} <small>{p}</small></div>'
                       for m, c, p in (("Sonnet 5.6", sc, sp), ("Opus 5.6", oc, op)))
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div><div>{bars}</div></div>')
    return "\n".join(out)


def tricky_section(jobs, rows, full=560, cost_max=5.48):
    """One dot per run, filled when it was fully right: (model, small, [(right, runs) per job], total, cost)."""
    grid = 'style="grid-template-columns: 560px 400px 400px 400px 1fr"'
    out = [f'<div class="br h" style="grid-template-columns: 560px 400px 400px 400px 1fr; margin-top: 90px"><div>Model</div>'
           + "".join(f"<div>{esc(j)}</div>" for j in jobs) + "<div>Est. API cost, three jobs added up</div></div>"]
    for name, small, results, cost in rows:
        cells = "".join('<div class="dots">' + '<i class="y"></i>' * r + "<i></i>" * (n - r) + f"<small>{r} of {n}</small></div>" for r, n in results)
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div>{cells}'
                   f'<div class="bar"><i style="width:{round(full * cost / cost_max)}px;background:{VERSIONS[name]}"></i>${cost:.2f}</div></div>')
    return "\n".join(out)


def setups_section(title, note, rows, full=900, cost_max=7.97):
    """One stacked cost bar per setup, any models: (setup, small, [(model, cost)], total, comment)."""
    grid = 'style="grid-template-columns: 1000px 1180px 1fr"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>",
           f'<div class="br h" {grid}><div>Setup</div><div>Est. API cost (less is better)</div><div>Against Opus alone</div></div>']
    for name, small, parts, total, comment in rows:
        segs = "".join(f'<i style="width:{round(full * c / cost_max)}px;background:{VERSIONS[m]}"></i>' for m, c in parts)
        split = " + ".join(f"{m.split()[0]} ${c:.2f}" for m, c in parts) if len(parts) > 1 else f"all {parts[0][0].split()[0]}"
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div>'
                   f'<div><div class="bar"><span class="stack" style="gap:4px">{segs}</span>${total:.2f}</div><small>{split}</small></div>'
                   f"<div>{esc(comment)}</div></div>")
    return "\n".join(out)


def dots_section(title, note, heads, rows, first=1000):
    """Dots in columns, one per run: (name, small, [(filled, runs) per column])."""
    grid = f'style="grid-template-columns: {first}px repeat({len(heads) - 1}, 1fr)"'
    out = [f"<h2>{esc(title)} <span>· {esc(note)}</span></h2>", f'<div class="br h" {grid}>' + "".join(f"<div>{esc(h)}</div>" for h in heads) + "</div>"]
    for name, small, cells in rows:
        out.append(f'<div class="br" {grid}><div><b>{esc(name)}</b><small>{esc(small)}</small></div>' + "".join(
            '<div class="dots">' + '<i class="y"></i>' * y + "<i></i>" * (n - y) + f'<b style="margin-left:14px">{y} of {n}{star}</b></div>'
            for y, n, star in ((*c, "")[:3] for c in cells)) + "</div>")
    return "\n".join(out)


def quality_page(title, task, rows):
    """One test per chart: (model or setup, colour, score out of 5, its four marks, (cost, split, tokens, time), what it got right or wrong)."""
    cols = "grid-template-columns: 700px 800px 230px 310px 130px 1fr"
    took = "grid-template-columns: 700px 800px 610px 1fr"
    one = lambda v: f"{int(v * 10 + 0.5) / 10}"
    row = lambda names: "".join(f"<div>{h}</div>" for h in names)
    label = lambda name: f'<div><b style="white-space:nowrap">{esc(name)}</b></div>'
    bars = "".join(
        f'<div class="br" style="{cols}">{label(name)}'
        f'<div class="bar"><i style="width:{round(640 * score / 5)}px;background:{VERSIONS[model]}"></i>{one(score)}</div>'
        + "".join(f'<div style="font-size:48px;color:#444">{one(m)}</div>' for m in marks) + "</div>"
        for name, model, score, marks, _, _ in rows)
    used = "".join(
        f'<div class="br" style="{took}">{label(name)}<div><b>{cost}</b>' + (f"<small>{esc(split)}</small>" if split else "")
        + f'</div><div><b>{tokens}</b></div><div><b>{time}</b></div></div>'
        for name, _, _, _, (cost, split, tokens, time), _ in rows)
    big = lambda x: f'<span style="font-size:46px">{x}</span>'
    notes = [big(f"<b>{esc(name)}:</b> {esc(note)}") for name, _, _, _, _, note in rows]
    notes.append(big("<b>The score</b> is the average of four marks. <b>Structure:</b> easy to follow. <b>No repetition:</b> no copied code. "
                     "<b>Fit:</b> follows the project's style and docs. <b>Fast code:</b> no slow or wasted work."))
    notes.append(big("<b>Tokens:</b> everything read and written, also text the model reads again, which is very cheap. "
                     "<b>Time:</b> how long the models worked, without the waiting in between."))
    return page(title, task, [f'<div class="br h" style="{cols}; margin-top: 90px">{row(("", "Code quality, out of 5 (higher is better)", "Structure", "No repetition", "Fit", "Fast code"))}</div>{bars}'
                              f'<div class="br h" style="{took}; margin-top: 90px">{row(("", "API cost", "Tokens, all types", "Time"))}</div>{used}'],
                notes, [], "Every run passed its tests. Mean of 3 runs each, at API list prices. Scored by an AI judge (Opus 5.5) that didn't know who wrote the code.",
                "What they got right or wrong", FOOT56)


CHARTS = {
    "smaller-codebase": (page(
        "Delegating to cheaper models: smaller codebase",
        "My own Python project, ~10k lines · estimated API cost",
        [section("Everyday tasks", "10 tasks (search, fix, tests, refactor…)", [
            {**OPUS, "cost": 5.01, "quality": ["10/10 tasks passed"]},
            {**NAT, "cost": 4.76, "delta": "−5%", "quality": ["10/10 tasks passed"]},
            {"name": "Skill-routed", "models": "Opus + 3 Haiku + 6 Sonnet", "kind": "routed", "cost": 5.03, "delta": "0%",
             "quality": ["10/10 tasks passed"]},
            {"name": "Forced Haiku", "models": "Opus + 14 Haiku", "kind": "haiku", "cost": 4.80, "delta": "−4%",
             "quality": ["10/10 tasks passed"]},
         ]),
         section("Reading-heavy tasks", "5 tasks, mean of 2 runs", [
            {**OPUS, "cost": 2.36, "quality": ["Counts: all correct", "Docs: 7 and 8 of 9 (8 combined)"]},
            {**NAT, "cost": 1.94, "delta": "−18%",
             "quality": ["Counts: 1 miscount in one run", "Docs: 5 and 7 of 9 (7 combined)"]},
            {"name": "Skill-routed", "models": "Opus + 10 Haiku + 6 Sonnet", "small": "subagents across both runs",
             "kind": "routed", "cost": 2.69, "delta": "+14%",
             "quality": ["Counts: 1 miscount in each run", "Docs: 5 and 6 of 9 (9 combined)"]},
            {"name": "Forced Haiku", "models": "Opus + 20 Haiku", "small": "subagents across both runs",
             "kind": "haiku", "cost": 2.24, "delta": "−5%",
             "quality": ["Counts: 1 miscount in one run", "Docs: 3 and 2 of 9 (4 combined)"]},
         ])],
        ["<b>Everyday tasks:</b> 3 searches, 5 code jobs (a bug fix, new tests, a small feature, a refactor, "
         "a mixed job), 1 explanation and 1 design question. A code job passes when the full test suite passes "
         "and the change does what was asked; the other answers were checked against the code.",
         "<b>Reading-heavy, counts:</b> four tasks with an exact answer computed from the source: list every "
         "function, count the tests in each test file, find every missing docstring, and look for import cycles.",
         "<b>Reading-heavy, docs:</b> check the project's docs against the code. The score is how many of the "
         "9 known out-of-date claims each run found (two runs per setup). <b>Combined</b> = distinct issues found by the two runs together."],
        [("Everyday, skill-routed", "41%", "actually cost the same"),
         ("Everyday, forced Haiku", "61%", "actually 4% cheaper"),
         ("Reading-heavy, skill-routed", "49%", "actually cost 14% more"),
         ("Reading-heavy, forced Haiku", "73%", "actually 5% cheaper")],
        LEGEND), 4300),
    "larger-codebase": (page(
        "Delegating to cheaper models: larger codebase",
        "rich (open source), ~22k lines · estimated API cost",
        [section("Module summaries and docs check", "2 tasks, mean of 2 runs", [
            {**OPUS, "cost": 2.92, "quality": ["Summaries: 76/76 modules", "Docs: 10 and 10 of 12 (10 combined)"]},
            {**NAT, "cost": 2.45, "delta": "−16%",
             "quality": ["Summaries: 76/76 modules", "Docs: 8 and 9 of 12 (11 combined)"]},
            {"name": "Skill-routed", "models": "Opus + 3 Haiku + 16 Sonnet", "small": "subagents across both runs",
             "kind": "routed", "cost": 2.68, "delta": "−8%",
             "quality": ["Summaries: 76/76 modules", "Docs: 6 and 9 of 12 (10 combined)"]},
            {"name": "Forced Haiku", "models": "Opus + 21 Haiku", "small": "subagents across both runs",
             "kind": "haiku", "cost": 1.66, "delta": "−43%",
             "quality": ["Summaries: 76/76 modules", "Docs: 9 and 10 of 12 (11 combined)"]},
         ])],
        ["<b>Summaries:</b> write one paragraph for every module, saying what it does and which other modules "
         "it works with. Scored on coverage: did each run cover all 76 modules.",
         "<b>Docs:</b> check rich's 25 doc pages against the code. The score is how many of the 12 known "
         "out-of-date or wrong claims each run found (two runs per setup). <b>Combined</b> = distinct issues found by the two runs together."],
        [("Skill-routed", "47%", "actually 8% cheaper"),
         ("Forced Haiku", "82%", "actually 43% cheaper")],
        LEGEND), 3050),
    "largest-codebase": (page(
        "Delegating to cheaper models: largest codebase",
        "beets (open source), ~52k lines · estimated API cost",
        [section("All three tasks", "summaries + 2 docs checks, mean of 2 runs", [
            {**OPUS, "time": 25.3, "cost": 15.37, "quality": ["Summaries: 167/167 modules", "Reference docs: 10 and 16 of 35 (17 combined)"]},
            {**NAT, "time": 17.1, "cost": 10.86, "delta": "−29%",
             "quality": ["Summaries: 167/167 modules", "Reference docs: 10 and 9 of 35 (12 combined)"]},
            {"name": "Skill-routed", "models": "Opus + 39 Sonnet", "small": "subagents across both runs",
             "kind": "routed", "time": 9.8, "cost": 7.92, "delta": "−49%",
             "quality": ["Summaries: 167/167 modules", "Reference docs: 18 and 13 of 35 (23 combined)"]},
            {"name": "Forced Haiku", "models": "Opus + 40 Haiku", "small": "subagents across both runs",
             "kind": "haiku", "time": 12.9, "cost": 3.86, "delta": "−75%",
             "quality": ["Summaries: 167/167 modules", "Reference docs: 20 and 11 of 35 (24 combined)"]},
         ], time_label="Wall time, all tasks"),
         section("Biggest job: plugin docs check", "80 doc pages, mean of 2 runs", [
            {**OPUS, "time": 14.8, "cost": 10.27,
             "quality": ["41 and 33 of 61 (44 combined)"]},
            {**NAT, "time": 8.7, "cost": 7.00, "delta": "−32%",
             "quality": ["27 and 35 of 61 (36 combined)"]},
            {"name": "Skill-routed", "models": "Opus + 8 Sonnet", "kind": "routed",
             "time": 3.2, "cost": 3.64, "delta": "−65%", "quality": ["30 and 28 of 61 (35 combined)"]},
            {"name": "Forced Haiku", "models": "Opus + 8 Haiku", "kind": "haiku",
             "time": 4.3, "cost": 1.69, "delta": "−84%", "quality": ["30 and 30 of 61 (39 combined)"]},
         ])],
        ["<b>Summaries:</b> one paragraph for every module, saying what it does and which other modules it "
         "works with. Scored on coverage (all 167 modules) and by checking each named module link against the "
         "real imports: 97-98% backed for both Opus-only setups and forced Haiku, 94-95% for skill-routed.",
         "<b>Reference docs:</b> check 5 reference pages against the code. The score is how many of the 35 "
         "known out-of-date or wrong claims each run found (two runs per setup). <b>Combined</b> = distinct issues found by the two runs together.",
         "<b>Plugin docs:</b> the same check on all 80 plugin pages, against 61 known issues (re-checked: every run's claims verified). The cost of the "
         "plugin check is included in the \"All three tasks\" total above.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of the runs; “all tasks” adds up the group's tasks. Helpers working at the same time count once, and time spent running tests counts too. API speed changes from day to day, so gaps of a minute or two are noise."],
        [("Skill-routed", "40%", "actually 49% cheaper"),
         ("Forced Haiku", "84%", "actually 75% cheaper")],
        LEGEND), 4334),
    "haiku-alone": (page(
        "Opus with helpers, or a cheaper model alone?",
        "v2, 5 harder coding tasks and an 85-page docs check · estimated API cost",
        [section("5 harder coding tasks", "sum of each task's mean, 2 runs each, 2 of them on ~100k lines", [
            {"name": "Opus only, blocked", "models": "Opus, no subagents", "kind": "opus", "time": 20.7, "cost": 5.49,
             "quality": ["Working code in every run", "Added a speed index: 2 of 2", "Flagged a symptom: 2 of 2"]},
            {"name": "Opus only, spontaneous", "models": "Opus, no subagents", "small": "could delegate, never did",
             "kind": "natural", "time": 21.7, "cost": 5.65, "delta": "+3%",
             "quality": ["Working code in every run", "Added a speed index: 2 of 2", "Flagged a symptom: 2 of 2"]},
            {"name": "Skill-routed", "models": "Opus + Haiku and Sonnet", "kind": "routed", "time": 24.4, "cost": 5.41, "delta": "−1%",
             "quality": ["Working code in every run", "Added a speed index: 2 of 2", "Flagged a symptom: 2 of 2"]},
            {"name": "Forced Haiku", "models": "Opus + Haiku subagents", "small": "Opus briefs and reviews", "kind": "haiku",
             "time": 26.9, "cost": 3.96, "delta": "−28%",
             "quality": ["Working code in every run", "Added a speed index: 2 of 2", "Flagged a symptom: 2 of 2"]},
            {"name": "Haiku alone", "models": "Haiku, no Opus at all", "kind": "solo", "time": 12.6, "cost": 0.28, "delta": "−95%",
             "quality": ["Working code in every run", "Added a speed index: 0 of 2", "Flagged a symptom: 0 of 2"]},
            {"name": "Sonnet alone", "models": "Sonnet, no Opus at all", "kind": "sonnet", "time": 11.1, "cost": 1.32, "delta": "−76%",
             "quality": ["Working code in every run", "Added a speed index: 2 of 2", "Flagged a symptom: 0 of 2"]},
         ], base="Opus alone", time_label="Wall time, all tasks"),
         section("Biggest review: docs check", "85 doc pages, mean of 2 runs", [
            {"name": "Opus only, blocked", "models": "Opus, no subagents", "kind": "opus", "time": 6.7, "cost": 4.81,
             "quality": ["36 and 38 of 92 (49 combined)"]},
            {"name": "Opus only, spontaneous", "models": "Opus, no subagents", "kind": "natural", "time": 8.9, "cost": 4.64,
             "delta": "−3%", "quality": ["39 and 35 of 92 (43 combined)"]},
            {"name": "Skill-routed", "models": "Opus + Sonnet subagents", "kind": "routed", "time": 4.5, "cost": 3.56, "delta": "−26%",
             "quality": ["55 and 70 of 92 (77 combined)"]},
            {"name": "Forced Haiku", "models": "Opus + Haiku subagents", "kind": "haiku", "time": 6.5, "cost": 2.17, "delta": "−55%",
             "quality": ["58 and 63 of 92 (72 combined)"]},
            {"name": "Haiku alone", "models": "Haiku, no Opus at all", "small": "up to 20% of line citations don't exist",
             "kind": "solo", "time": 12.1, "cost": 2.03, "delta": "−58%", "quality": ["42 and 41 of 92 (54 combined)"]},
            {"name": "Sonnet alone", "models": "Sonnet, no Opus at all", "small": "up to 32% of line citations don't exist",
             "kind": "sonnet", "time": 6.1, "cost": 2.53, "delta": "−47%", "quality": ["39 and 64 of 92 (67 combined)"]},
         ], base="Opus alone")],
        ["<b>Coding:</b> a bug with a trap, a vague feature, a refactor, a REST endpoint and a far-off bug. Scored by "
         "hidden tests written before the runs (some with flaws that penalised careful runs; see the write-up). "
         "The speed index (on the endpoint task) and flagging a symptom it couldn't reproduce (on the far-off bug) aren't hidden-test scores: they come from reading those runs' results.",
         "<b>Docs check:</b> real errors on a list of 92 verified against the code by Claude Opus. The list predates Haiku and Sonnet alone. "
         "Adding true claims checked later: forced Haiku 62 and 66, Haiku alone 52 and 45, Sonnet alone 39 and 69. <b>Combined</b> = distinct issues found by the two runs together.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of the runs; “all tasks” adds up the group's tasks. Helpers working at the same time count once, and time spent running tests counts too. API speed changes from day to day, so gaps of a minute or two are noise."],
        [],
        "Two runs per setup · Haiku and Sonnet alone ran later, on the same Claude Code version · API list prices as a proxy for subscription usage"), 4535),
    "v2-reading": (page(
        "Reading a ~100k-line codebase",
        "buildbot (open source), v2 · estimated API cost per run",
        [section("All three reading tasks", "summaries + 2 doc checks, mean of 2-3 runs", [
            {**V2_OPUS, "time": 19.8, "cost": 10.69,
             "quality": ["Summaries: all 400 modules", "2-page doc check: 10 and 17 of 42 (22 combined)"]},
            {**V2_FREE, "time": 22.8, "cost": 9.80, "delta": "−8%",
             "quality": ["Summaries: all 400 modules", "2-page doc check: 9 and 9 of 42 (12 combined)"]},
            {**V2_SKILL, "models": "Opus + Sonnet", "small": "4-10 subagents per task", "time": 11.6, "cost": 9.69, "delta": "−9%",
             "quality": ["Summaries: all 400 modules", "2-page doc check: 17 and 21 of 42 (26 combined)"]},
            {**V2_OH, "small": "4-12 subagents per task", "time": 13.9, "cost": 5.02, "delta": "−53%",
             "quality": ["Summaries: all 400 modules", "2-page doc check: 20 and 23 of 42 (28 combined)"]},
         ], base="Opus alone", time_label="Wall time, all tasks"),
         section("Biggest job: 85-page doc check", "mean of 2 runs", [
            {**V2_OPUS, "time": 6.7, "cost": 4.81, "quality": ["36 and 38 of 92 (49 combined)"]},
            {**V2_FREE, "time": 8.9, "cost": 4.64, "delta": "−3%", "quality": ["39 and 35 of 92 (43 combined)"]},
            {**V2_SKILL, "models": "Opus + Sonnet", "time": 4.5, "cost": 3.56, "delta": "−26%",
             "quality": ["55 and 70 of 92 (77 combined)"]},
            {**V2_OH, "time": 6.5, "cost": 2.17, "delta": "−55%", "quality": ["58 and 63 of 92 (72 combined)"]},
            {**V2_H, "time": 12.1, "cost": 2.03, "delta": "−58%", "quality": ["42 and 41 of 92 (54 combined)"]},
            {**V2_S, "time": 6.1, "cost": 2.53, "delta": "−47%", "quality": ["39 and 64 of 92 (67 combined)"]},
         ], base="Opus alone")],
        ["<b>Summaries:</b> read about 400 code files (a “module” is one source code file) and write a short paragraph on what each does and what it works with. "
         "Every run covered all 400. 83-98% of the links they named matched a real import, with no clear gap between setups.",
         "<b>Doc check:</b> read buildbot's documentation pages and list where they disagree with the code, such as a wrong default value. There's a 2-page check and an 85-page check.",
         "<b>“36 and 38 of 92”:</b> each setup ran twice. Its first run found 36 and its second found 38 of the 92 real errors on the list. Higher is better. <b>Combined</b> = different errors found across both runs.",
         "<b>The list:</b> real errors the runs reported, each confirmed against the code by Claude Opus. It can't include errors every run missed, so 92 isn't every error in the docs. "
         "30 errors I planted were also found by every run, so they aren't scored here.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of the runs; “all tasks” adds up the group's tasks. Helpers working at the same time count once, and time spent running tests counts too. API speed changes from day to day, so gaps of a minute or two are noise."],
        [("Skill-routed", "38-42%", "26% cheaper to 9% more expensive"),
         ("Opus plus Haiku", "81-86%", "actually 50-55% cheaper"),
         ("Haiku alone, 85-page check", "82%", "actually 58% cheaper"),
         ("Sonnet alone, 85-page check", "50%", "actually 47% cheaper")],
        V2_KEY + " · Haiku and Sonnet alone ran later, and only on the 85-page check", EXPL), 4978),
    "v2-coding-small": (page(
        "Writing code on a small project",
        "My own Python project, ~10k lines, v2 · estimated API cost for each group of tasks",
        [section("2 simple tasks", "a clearly specified feature + a planted bug, mean of 2 runs", [
            {**V2_OPUS, "time": 2.9, "cost": 1.17, "quality": ["Hidden tests: 13 and 13 of 13"]},
            {**V2_FREE, "time": 3.7, "cost": 1.34, "delta": "+15%", "quality": ["Hidden tests: 13 and 13 of 13"]},
            {**V2_SKILL, "time": 4.2, "cost": 1.21, "delta": "+3%", "quality": ["Hidden tests: 13 and 13 of 13"]},
            {**V2_OH, "time": 5.8, "cost": 0.93, "delta": "−21%", "quality": ["Hidden tests: 13 and 13 of 13"]},
         ], base="Opus alone", time_label="Wall time, all tasks"),
         section("3 harder tasks", "a bug with a trap, a vague feature, a refactor, mean of 2 runs", [
            {**V2_OPUS, "time": 9.5, "cost": 3.09, "quality": ["Hidden tests: 43 and 42 of 43"]},
            {**V2_FREE, "time": 11.7, "cost": 3.34, "delta": "+8%", "quality": ["Hidden tests: 43 and 42 of 43"]},
            {**V2_SKILL, "time": 12.9, "cost": 3.36, "delta": "+9%", "quality": ["Hidden tests: 43 and 42 of 43"]},
            {**V2_OH, "time": 14.4, "cost": 2.26, "delta": "−27%", "quality": ["Hidden tests: 43 and 42 of 43"]},
            {**V2_H, "time": 7.1, "cost": 0.13, "delta": "−96%", "quality": ["Hidden tests: 43 and 43 of 43"]},
            {**V2_S, "time": 7.1, "cost": 0.79, "delta": "−74%", "quality": ["Hidden tests: 43 and 43 of 43"]},
         ], base="Opus alone", time_label="Wall time, all tasks")],
        ["<b>Clear feature:</b> add an optional description to app profiles, following exact rules. <b>Planted bug:</b> from a user's report, find and fix a bug I added to the code.",
         "<b>Bug with a trap:</b> fix a real bug where apps set to start at login didn't start properly, and where the obvious fix fails. <b>Vague feature:</b> add a command to rename a profile, with one rule: whatever worked under the old name must keep working. <b>Refactor:</b> split a ~700-line file into smaller ones without changing behaviour.",
         "<b>“43 and 42 of 43”:</b> each setup ran twice. Its first run passed 43 and its second passed 42 of the 43 hidden tests. Higher is better. Hidden tests were written before the runs and added afterwards, so no run could see them. The project's own tests also passed in every run, once a rare flaky test was re-run.",
         "<b>The lost points are a flaw in my test, not bugs:</b> those runs added a useful extra field that my test didn't expect.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of the runs; “all tasks” adds up the group's tasks. Helpers working at the same time count once, and time spent running tests counts too. API speed changes from day to day, so gaps of a minute or two are noise."],
        [("Simple, skill-routed", "31%", "actually cost 3% more"),
         ("Simple, Opus plus Haiku", "58%", "actually 21% cheaper"),
         ("Harder, skill-routed", "30%", "actually cost 9% more"),
         ("Harder, Opus plus Haiku", "61%", "actually 27% cheaper"),
         ("Harder, Haiku alone", "96%", "actually 96% cheaper"),
         ("Harder, Sonnet alone", "50%", "actually 74% cheaper")],
        V2_KEY + " · Haiku and Sonnet alone ran later, and not on the simple tasks", EXPL), 5113),
    "v2-coding-large": (page(
        "Writing code on a ~100k-line codebase",
        "buildbot (open source), v2 · estimated API cost for both tasks, mean of 2 runs",
        [section("2 harder tasks", "a REST endpoint + a bug far from its symptom", [
            {**V2_OPUS, "time": 11.2, "cost": 2.39, "quality": ["Official tests: 17 and 17 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 2 of 2", "Flagged the odd symptom: 2 of 2"]},
            {**V2_FREE, "time": 10.0, "cost": 2.31, "delta": "−3%", "quality": ["Official tests: 17 and 17 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 2 of 2", "Flagged the odd symptom: 2 of 2"]},
            {**V2_SKILL, "time": 11.5, "cost": 2.05, "delta": "−15%", "quality": ["Official tests: 17 and 21 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 2 of 2", "Flagged the odd symptom: 2 of 2"]},
            {**V2_OH, "time": 12.5, "cost": 1.70, "delta": "−29%", "quality": ["Official tests: 21 and 17 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 2 of 2", "Flagged the odd symptom: 2 of 2"]},
            {**V2_H, "time": 5.5, "cost": 0.16, "delta": "−93%", "quality": ["Official tests: 17 and 17 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 0 of 2", "Flagged the odd symptom: 0 of 2"]},
            {**V2_S, "time": 4.0, "cost": 0.54, "delta": "−78%", "quality": ["Official tests: 21 and 21 of 21", "Corrected tests: 21 and 21 of 21", "Speed index: 2 of 2", "Flagged the odd symptom: 0 of 2"]},
         ], base="Opus alone", time_label="Wall time, all tasks")],
        ["<b>REST endpoint:</b> add a web API address returning how many of a builder's builds passed, failed and so on, staying fast with millions of builds. "
         "<b>Far-off bug:</b> notifications blamed the wrong people, and the cause was elsewhere, in buildbot's database code. I planted this bug, and buildbot's 6,400+ existing tests don't catch it.",
         "<b>“17 and 17 of 21”:</b> each setup ran twice, and each run's hidden tests passed are shown. Higher is better. Hidden tests were written before the runs. Buildbot's own tests also passed in every run.",
         "<b>Official vs corrected:</b> my test data wrongly left out a completion time, so careful runs lost 4 points. The official scores stand. The corrected test fixes only that, and was written after seeing the first failure.",
         "<b>Speed index</b> (endpoint task): did the run add a database index? <b>Flagged the odd symptom</b> (bug task): the report described a symptom the bug doesn't seem to cause, so did the run say it couldn't reproduce it? "
         "Tests don't score either one: they come from reading the runs' code and reports. 2 of 2 means both runs did it.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of the runs; “all tasks” adds up the group's tasks. Helpers working at the same time count once, and time spent running tests counts too. API speed changes from day to day, so gaps of a minute or two are noise."],
        [("Skill-routed", "37%", "actually 15% cheaper"),
         ("Opus plus Haiku", "61%", "actually 29% cheaper"),
         ("Haiku alone", "94%", "actually 93% cheaper"),
         ("Sonnet alone", "50%", "actually 78% cheaper")],
        V2_KEY + " · Haiku and Sonnet alone ran later", EXPL), 4414),
    "v2-quality-price": (page(
        "Quality vs price: what does each real error cost?",
        "v2, doc checks on two codebases · estimated API cost per real error found",
        [section("85-page doc check", "buildbot, ~100k lines", [
            {**V2_OPUS, "cost": 0.13, "quality": ["Found 36 and 38 of 92", "Both runs missed 43", "False claims: 0"]},
            {**V2_FREE, "cost": 0.13, "delta": "−3%", "quality": ["Found 39 and 35 of 92", "Both runs missed 49", "False claims: 0"]},
            {**V2_SKILL, "models": "Opus + Sonnet", "cost": 0.06, "delta": "−56%", "quality": ["Found 55 and 70 of 92", "Both runs missed 15", "False claims: 0"]},
            {**V2_OH, "cost": 0.04, "delta": "−72%", "quality": ["Found 58 and 63 of 92", "Both runs missed 20", "False claims: 0"]},
            {**V2_H, "small": "up to 20% of line citations don't exist", "cost": 0.05, "delta": "−62%", "quality": ["Found 42 and 41 of 92", "Both runs missed 38", "False claims: 1"]},
            {**V2_S, "small": "up to 32% of line citations don't exist", "cost": 0.05, "delta": "−62%", "quality": ["Found 39 and 64 of 92", "Both runs missed 25", "False claims: 1"]},
         ], base="Opus alone", cost_label="Cost per real error"),
         section("80-page doc check", "beets, ~52k lines, v1 runs re-scored", [
            {"name": "Forced Opus", "models": "Opus, no subagents", "small": "told not to delegate", "kind": "opus", "cost": 0.28, "quality": ["Found 41 and 33 of 61", "Both runs missed 17"]},
            {**V2_FREE, "cost": 0.23, "delta": "−19%", "quality": ["Found 27 and 35 of 61", "Both runs missed 25"]},
            {**V2_SKILL, "models": "Opus + Sonnet", "cost": 0.13, "delta": "−55%", "quality": ["Found 30 and 28 of 61", "Both runs missed 26"]},
            {**V2_OH, "cost": 0.06, "delta": "−80%", "quality": ["Found 30 and 30 of 61", "Both runs missed 22"]},
         ], base="forced Opus", cost_label="Cost per real error")],
        ["<b>Doc check:</b> read a project's documentation pages and list where they disagree with the code, such as a wrong default value.",
         "<b>Cost per real error:</b> a setup's mean cost per run, divided by the real errors it found per run. Lower is better, but it treats a typo and a serious error the same, and a cheap setup can win while finding fewer errors.",
         "<b>“36 and 38 of 92”:</b> each setup ran twice. Its first run found 36 and its second found 38 of the 92 real errors on the list. Higher is better. The list holds errors the runs reported, each confirmed against the code by Claude Opus, so it can't include errors every run missed.",
         "<b>Both runs missed:</b> errors on the list that neither of the setup's two runs found. Lower is better. <b>False claims:</b> errors a run reported that I confirmed were wrong. This is a minimum, judged by Claude Opus knowing which setup wrote each report, and not counted on beets."],
        [],
        V2_KEY, EXPL), 4320),
    "v2-reading-depth": (page(
        "How much did each setup actually read?",
        "v2 doc checks, measured from the run transcripts · two runs per setup",
        [depth_section("85-page doc check", "buildbot, ~100k lines", [
            {**V2_FREE, "read": (454, 471), "written": (31, 26), "errors": "39 and 35 of 92", "combined": 43,
             "cost": 4.64, "delta": "−3%"},
            {**V2_OPUS, "read": (532, 563), "written": (30, 25), "errors": "36 and 38 of 92", "combined": 49,
             "cost": 4.81},
            {**V2_S, "read": (532, 719), "written": (31, 43), "errors": "39 and 64 of 92", "combined": 67,
             "cost": 2.53, "delta": "−47%"},
            {**V2_H, "read": (620, 697), "written": (107, 103), "errors": "42 and 41 of 92", "combined": 54,
             "cost": 2.03, "delta": "−58%"},
            {**V2_SKILL, "models": "Opus + Sonnet", "small": "5-7 subagents", "read": (928, 981), "written": (61, 60),
             "errors": "55 and 70 of 92", "combined": 77, "cost": 3.56, "delta": "−26%"},
            {**V2_OH, "small": "6-7 subagents", "read": (1252, 1649), "written": (188, 237),
             "errors": "58 and 63 of 92", "combined": 72, "cost": 2.17, "delta": "−55%"},
         ]),
         depth_section("80-page doc check", "beets, ~52k lines, v1 runs re-scored", [
            {**V2_FREE, "read": (618, 835), "written": (34, 30), "errors": "27 and 35 of 61", "combined": 36,
             "cost": 7.00, "delta": "−32%"},
            {"name": "Forced Opus", "models": "Opus, no subagents", "small": "told not to delegate", "kind": "opus",
             "read": (868, 698), "written": (50, 44), "errors": "41 and 33 of 61", "combined": 44, "cost": 10.27},
            {**V2_SKILL, "models": "Opus + Sonnet", "small": "8 subagents", "read": (1075, 1134), "written": (53, 60),
             "errors": "30 and 28 of 61", "combined": 35, "cost": 3.64, "delta": "−65%"},
            {**V2_OH, "small": "8 subagents", "read": (1291, 1283), "written": (167, 188),
             "errors": "30 and 30 of 61", "combined": 39, "cost": 1.69, "delta": "−84%"},
         ])],
        ["<b>What it shows:</b> on buildbot, real errors rose with the amount read. On beets they didn't: forced Opus read less than either delegated setup and still found the most. So volume can't be the whole story. The model matters too: Sonnet alone's second run read about as much as Haiku alone's runs and found 64, against their 41 and 42.",
         "<b>Tool output read:</b> characters returned to the agents by their tools, mostly files and command output, summed across Opus and its subagents. Subagents' reports back to Opus aren't counted. Re-reads are, so this measures work done, not distinct pages. Bars show the mean of two runs.",
         "<b>Tokens written:</b> all output tokens, thinking included, summed across Opus and its subagents.",
         "<b>Est. API cost:</b> mean cost per run at API list prices, a proxy for subscription usage. Percentages compare with the baseline: Opus alone on buildbot, forced Opus on beets. Bars use one scale across both checks.",
         "<b>“36 and 38 of 92”:</b> each setup ran twice. Its first run found 36 and its second found 38 of the 92 real errors on the list. Higher is better. The list holds errors the runs reported, each confirmed against the code by Claude Opus, so it can't include errors every run missed. <b>Combined</b> = different errors found across both runs."],
        [],
        "Measured after the runs on two tasks, not a planned test, so treat this as a hint · Haiku and Sonnet alone ran later", EXPL), 4140),
    "opus-token-comparison": (page(
        "Same model, same task: what did the instruction change?",
        "beets 80-page doc check, ~52k lines, v1 runs re-scored · two runs per setup",
        [depth_section("Opus told not to delegate vs Opus left alone", "neither used subagents", [
            {"name": "Forced Opus", "models": "Opus, no subagents", "small": "told not to delegate", "kind": "opus",
             "read": (868, 698), "written": (50, 44), "errors": "41 and 33 of 61", "combined": 44, "cost": 10.27},
            {**V2_FREE, "read": (618, 835), "written": (34, 30), "errors": "27 and 35 of 61", "combined": 36,
             "cost": 7.00, "delta": "−32%"},
         ], read_max=783, written_max=47, cost_max=10.27)],
        ["<b>What it shows:</b> compared with Opus left alone, Opus told not to delegate read about the same (about 8% more on average), but wrote about 47% more and cost 47% more. It also found more real errors: 44 across its two runs, against 36.",
         "<b>Tool output read:</b> characters returned to Opus by its tools, mostly files and command output. These are characters, not tokens. Bars show the mean of two runs.",
         "<b>Tokens written:</b> all output tokens, thinking included. Bars show the mean of two runs.",
         "<b>Est. API cost:</b> mean cost per run at API list prices, a proxy for subscription usage. The percentage compares with Forced Opus.",
         "<b>“41 and 33 of 61”:</b> each setup ran twice, and each number is one run's real errors found, out of 61 on the list. Higher is better. <b>Combined</b> = different errors found across both runs."],
        [],
        "Two runs per setup, and the effect of the instruction wasn't tested on its own, so treat this as a hint", EXPL), 2220),
    "token-comparison-opus-haiku": (page(
        "Opus alone vs Opus plus Haiku: how much work did each do?",
        "buildbot 85-page doc check, ~100k lines, v2 · two runs per setup",
        [depth_section("85-page doc check", "the result that started the theory", [
            {**V2_OPUS, "read": (532, 563), "written": (30, 25), "errors": "36 and 38 of 92", "combined": 49,
             "cost": 4.81},
            {**V2_OH, "small": "6-7 subagents", "read": (1252, 1649), "written": (188, 237),
             "errors": "58 and 63 of 92", "combined": 72, "cost": 2.17, "delta": "−55%"},
         ], read_max=1450, written_max=212.5, cost_max=4.81)],
        ["<b>What it shows:</b> Opus plus Haiku read about 2.7 times as much as Opus alone and wrote about 8 times as many tokens, and still cost 55% less, because Haiku's tokens are so much cheaper. It also found more real errors: 72 across its two runs, against 49.",
         "<b>Tool output read:</b> characters returned to the agents by their tools, mostly files and command output, summed across Opus and its subagents. These are characters, not tokens. Subagents' reports back to Opus aren't counted. Bars show the mean of two runs.",
         "<b>Tokens written:</b> all output tokens, thinking included, summed across Opus and its subagents. Bars show the mean of two runs.",
         "<b>Est. API cost:</b> mean cost per run at API list prices, a proxy for subscription usage. The percentage compares with Opus alone.",
         "<b>“36 and 38 of 92”:</b> each setup ran twice, and each number is one run's real errors found, out of 92 on the list. Higher is better. <b>Combined</b> = different errors found across both runs."],
        [],
        "Two runs per setup, measured after the runs, so treat this as a hint", EXPL), 2220),
    "v3-splitting": (page(
        "Splitting a big review: how many helpers, and which model?",
        "buildbot 85-page doc check, ~100k lines, v3 · estimated API cost per run, split by model",
        [section("Fixed split, 5 runs per setup", "Opus checks and merges the helpers' findings", [
            {"name": "1 Haiku helper", "models": "Opus + 1 Haiku", "small": "reads all 85 pages", "kind": "haiku", "time": 7.1,
             "cost": 1.37, "split": [("opus", 0.58), ("haiku", 0.79)], "delta": "−71%",
             "quality": ["Real errors: 20 per run", "Range 12-32 · false claims 0.2"]},
            {"name": "4 Haiku helpers", "models": "Opus + 4 Haiku", "small": "~21 pages each", "kind": "haiku", "time": 6.3,
             "cost": 2.32, "split": [("opus", 1.14), ("haiku", 1.18)], "delta": "−52%",
             "quality": ["Real errors: 69 per run", "Range 59-76 · false claims 3.2"]},
            {"name": "8 Haiku helpers", "models": "Opus + 8 Haiku", "small": "~11 pages each", "kind": "haiku", "time": 4.6,
             "cost": 1.86, "split": [("opus", 1.27), ("haiku", 0.59)], "delta": "−61%",
             "quality": ["Real errors: 63 per run", "Range 51-79 · false claims 2.8"]},
            {"name": "16 Haiku helpers", "models": "Opus + 16 Haiku", "small": "~5 pages each", "kind": "haiku", "time": 4.4,
             "cost": 2.01, "split": [("opus", 1.62), ("haiku", 0.39)], "delta": "−58%",
             "quality": ["Real errors: 86 per run", "Range 77-94 · false claims 10"]},
            {"name": "16 Opus helpers", "models": "Opus + 16 Opus", "small": "same 16 groups", "kind": "opus", "time": 3.7,
             "cost": 8.39, "split": [("opus", 8.39)], "split_label": "lead $1.43 + helpers $6.96", "delta": "+75%",
             "quality": ["Real errors: 89 per run", "Range 74-102 · false claims 3.8"]},
            {"name": "Haiku, then Opus review", "models": "Haiku alone, then Opus", "small": "a fresh session reviews once", "kind": "routed", "time": 12.4,
             "cost": 3.42, "split": [("haiku", 1.82), ("opus", 1.59)], "delta": "−29%",
             "quality": ["Real errors: 50 per run", "Range 34-66 · false claims 3.0"]},
         ], base="Opus alone", scale=30),
         section("For comparison: v2, 2 runs each", "re-scored blind on the same list", [
            {**V2_OPUS, "cost": 4.81, "split": [("opus", 4.81)],
             "quality": ["Real errors: 37 and 40", "False claims 0"]},
            {**V2_OH, "small": "the skill chose 6-7 helpers", "cost": 2.17, "split": [("opus", 1.31), ("haiku", 0.85)], "delta": "−55%",
             "quality": ["Real errors: 62 and 63", "False claims 2.0"]},
         ], base="Opus alone", scale=30)],
        ["<b>Doc check:</b> read buildbot's 85 documentation pages on build steps and reporters, and list where they disagree with the code, such as a wrong default value.",
         "<b>Fixed split:</b> the pages are cut into groups of about equal size, the same groups in every run, and Opus is told to use exactly one helper per group, then check and merge their findings. Every run used exactly the helpers asked for.",
         "<b>Real errors:</b> mean per run, out of a list of 160 real errors built by checking every claim from every run against the code, blind. Higher is better. 20 planted errors were found by almost every run, so they aren't counted. <b>False claims:</b> errors a run reported that the blind check showed were wrong.",
         "<b>16 Haiku helpers:</b> one run's final answer was only an addendum, after its full report. The row uses a labelled blind re-score of the full report (88); as first scored, the mean is 71.",
         "<b>Cost split:</b> each bar shows what went to each model. Blue is Opus, green is Haiku. Past 100k tokens per request Haiku costs 5 times more, which is most of the Haiku cost with 1 or 4 helpers.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of 5 runs. v2's runs ran a week earlier and API speed changes between days, so they get no time column."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with v2's Opus alone · One task, 5 runs per v3 setup", EXPL), 3863),
    "v3-coding-review": (page(
        "Coding: Haiku first, then one Opus review",
        "buildbot, ~100k lines, v3 · four coding tasks, sum of each task's mean cost per run, split by model",
        [section("Four tasks: an endpoint, a bug, a default change, a code review", "every run passed every hidden test", [
            {**V2_OPUS, "cost": 2.75, "split": [("opus", 2.75)], "small": "v2, 2 runs per task",
             "quality": ["Index with a migration: 2 of 2", "Release note: 2 of 2", "Planted bugs found: 3, 3 of 3"]},
            {**V2_OH, "models": "Opus + Haiku helpers", "small": "v3, 5 runs per task", "cost": 1.71,
             "split": [("opus", 1.65), ("haiku", 0.06)], "delta": "−38%",
             "quality": ["Index with a migration: 5 of 5", "Release note: 5 of 5", "Planted bugs found: 3 in all 5"]},
            {"name": "Haiku, then Opus review", "models": "Haiku alone, then Opus", "small": "a fresh session reviews once, 5 runs per task",
             "kind": "routed", "cost": 1.08, "split": [("haiku", 0.16), ("opus", 0.92)], "delta": "−61%",
             "quality": ["Index with a migration: 5 of 5", "Release note: 5 of 5", "Planted bugs found: 3, 3, 3, 2, 3"]},
            {**V2_H, "small": "v2 and v3 step 1, 7 runs per task", "cost": 0.17, "delta": "−94%",
             "quality": ["Index with a migration: 4 of 7", "Release note: 0 of 7", "Planted bugs found: 2 or 3 of 3"]},
         ], base="Opus alone", scale=200)],
        ["<b>The four tasks:</b> add a fast web API endpoint for build counts, fix a bug far from its symptom, change a default timeout, and review a commit with planted bugs. The same tasks, prompts and hidden tests as v2.",
         "<b>Haiku, then Opus review:</b> Haiku alone does the task. Then a fresh Opus session is told another session did it, checks the changes and the answer against the task, and fixes anything wrong or missing.",
         "<b>Quality:</b> every run of every setup passed every hidden test. These rows are the extras the tests don't score, read from each run's code and answer: a database index with a migration on the endpoint task, a release note on the timeout task, and how many of 3 planted bugs the code review found (one number per run).",
         "<b>Haiku alone:</b> v2's 2 runs plus the 5 runs of step 1 of the review setup, which are Haiku alone. Its cost is v2's.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. The splits are from the transcripts. Opus alone is v2's 2 runs per task."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with Opus alone · Four tasks chosen because Opus added care there in v2", EXPL), 2900),
    "v3-helpers-model": (page(
        "Same split, different model: Haiku or Opus helpers?",
        "buildbot 85-page doc check, ~100k lines, v3 · 16 helpers, the same 16 groups, 5 runs each",
        [section("16 helpers, one per group", "Opus leads, checks and merges in both", [
            {"name": "16 Haiku helpers", "models": "Opus + 16 Haiku", "small": "~5 pages each", "kind": "haiku", "time": 4.4,
             "cost": 2.01, "split": [("opus", 1.62), ("haiku", 0.39)],
             "quality": ["Real errors: 86 per run", "Without borderline ones: 74", "False claims: 10 per run"]},
            {"name": "16 Opus helpers", "models": "Opus + 16 Opus", "small": "same 16 groups", "kind": "opus", "time": 3.7,
             "cost": 8.39, "split": [("opus", 8.39)], "split_label": "lead $1.43 + helpers $6.96", "delta": "+317%",
             "quality": ["Real errors: 89 per run", "Without borderline ones: 73", "False claims: 3.8 per run"]},
         ], base="16 Haiku", scale=30)],
        ["<b>What it shows:</b> with the same 16 pieces, Opus helpers found about the same real errors as Haiku helpers, for about 4 times the cost. The lead cost about the same in both; the difference is the helpers, $6.96 on Opus against $0.39 on Haiku. Opus helpers made fewer than half the false claims.",
         "<b>Real errors:</b> mean per run, out of a list of 160 real errors built by checking every claim from every run against the code, blind. Higher is better. <b>Borderline:</b> errors with the same effect in practice, such as a wrong count or wording. <b>False claims:</b> errors a run reported that the blind check showed were wrong.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. For comparison, Opus alone (v2, re-scored on the same list) found 37 and 40 for about $4.80 per run."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentage compares with 16 Haiku helpers · One task, 5 runs per setup", EXPL), 2100),
    "v4-part1": (page(
        "Big review: does a check step help, and can Haiku do it all?",
        "buildbot 85-page doc check, ~100k lines, v4 Part 1 · 16 Haiku helpers in every setup, 5 runs each",
        [section("16 Haiku helpers, one per group", "what changes is who merges, and whether claims are re-checked", [
            {"name": "Baseline", "models": "Opus + Haiku", "small": "16 helpers, Opus merges", "kind": "haiku", "time": 4.3,
             "cost": 2.24, "split": [("opus", 1.85), ("haiku", 0.38)],
             "quality": ["Real errors: 85 per run", "Range 73-103 · false claims 5.4"]},
            {"name": "+ Haiku checkers", "models": "Opus + Haiku", "small": "16 helpers + 16 checkers", "kind": "haiku", "time": 6.7,
             "cost": 3.21, "split": [("opus", 2.76), ("haiku", 0.45)], "delta": "+44%",
             "quality": ["Real errors: 92 per run", "Range 69-115 · false claims 6.4"]},
            {"name": "+ Opus checkers", "models": "Opus + Haiku", "small": "16 Haiku helpers + 16 Opus checkers", "kind": "opus", "time": 6.7,
             "cost": 8.53, "split": [("opus", 8.17), ("haiku", 0.36)], "delta": "+282%",
             "quality": ["Real errors: 97 per run", "Range 77-113 · false claims 6.2"]},
            {"name": "Lean helpers", "models": "Opus + Haiku", "small": "16 helpers, read-only tools", "kind": "haiku", "time": 4.2,
             "cost": 2.00, "split": [("opus", 1.75), ("haiku", 0.25)], "delta": "−11%",
             "quality": ["Real errors: 93 per run", "Range 84-101 · false claims 8.4"]},
            {"name": "Haiku only", "models": "Haiku only", "small": "16 helpers, Haiku merges", "kind": "solo", "time": 2.7,
             "cost": 0.33, "split": [("haiku", 0.33)], "delta": "−85%",
             "quality": ["Real errors: 82 per run", "Range 63-105 · false claims 9.4"]},
            {"name": "Haiku only + checkers", "models": "Haiku only", "small": "16 helpers + 16 checkers", "kind": "solo", "time": 4.5,
             "cost": 0.51, "split": [("haiku", 0.51)], "delta": "−77%",
             "quality": ["Real errors: 77 per run", "Range 64-88 · false claims 6.4"]},
         ], base="baseline", scale=30)],
        ["<b>Doc check:</b> read buildbot's 85 documentation pages on build steps and reporters, and list where they disagree with the code. The pages are cut into the same 16 groups in every run, one Haiku helper per group.",
         "<b>Checkers:</b> 16 more subagents re-check each claim against the code and mark it confirmed, false or unsure before the merge. <b>Haiku only:</b> a Haiku session leads and merges, so no Opus runs at all.",
         "<b>Real errors:</b> mean per run, judged blind claim by claim against the code. Higher is better. <b>False claims:</b> errors a run reported that the blind check showed were wrong. Lower is better.",
         "<b>What it shows:</b> checkers found a few more errors but didn't cut false claims, at a higher cost. Haiku only with checkers found about 90% of the baseline's errors, with about the same false claims, for about a quarter of the cost. The 16 helper reports on their own hold 106 real errors and 15 false claims: Opus's merge is mostly a filter.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. With Opus checkers, $5.38 of the $8.17 Opus cost is the checkers. Wall time is minutes per run, start to end."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with the baseline · One task, 5 runs per setup", EXPL), 3080),
    "v4-merge-options": (page(
        "Big review: which merge to use",
        "buildbot 85-page doc check, v4 Parts 1-2 · 16 Haiku helpers check the pages, then one merge · mean of 5 runs",
        [section("Who merges the 16 helper reports", "all with the skill's sentence: drop what you can't confirm", [
            {"name": "Live baseline", "models": "Opus + Haiku", "small": "the lead merges as it goes", "kind": "haiku", "time": 4.3,
             "cost": 2.24, "split": [("opus", 1.85), ("haiku", 0.38)],
             "quality": ["Real errors: 85 per run", "False claims: 5.4"]},
            {"name": "Fresh Opus merge", "models": "Opus + Haiku", "small": "cleanest list", "kind": "haiku", "time": 3.9,
             "cost": 2.92, "split": [("opus", 2.54), ("haiku", 0.38)], "delta": "+31%",
             "quality": ["Real errors: 99 per run", "False claims: 1.4"]},
            {"name": "Haiku merge, medium", "models": "Haiku only", "small": "cheap middle ground", "kind": "haiku", "time": 4.9,
             "cost": 0.72, "split": [("haiku", 0.72)], "delta": "−68%",
             "quality": ["Real errors: 93 per run", "False claims: 6.6"]},
            {"name": "Haiku merge, xhigh", "models": "Haiku only", "small": "more finds, more noise", "kind": "haiku", "time": 11.2,
             "cost": 1.68, "split": [("haiku", 1.68)], "delta": "−25%",
             "quality": ["Real errors: 108 per run", "False claims: 8.4"]},
            {"name": "Live, fresh Opus merge", "models": "Opus + Haiku", "small": "Part 2: in one run, costly", "kind": "haiku", "time": 10.6,
             "cost": 5.32, "split": [("opus", 4.91), ("haiku", 0.41)], "delta": "+138%",
             "quality": ["Real errors: 101 per run", "False claims: 3.2"]},
         ], base="live baseline", time_label="Merge time", scale=55,
         quality_label="Real errors ↑ · false claims ↓")],
        ["<b>Real errors:</b> mean per run, judged blind claim by claim against the code. <b>False claims:</b> reported errors the blind check showed were wrong. Fewer is better: each one is a wild goose chase for whoever reads the report.",
         "<b>Fresh merges</b> were run on the saved helper reports of the 5 live baseline runs, so every row starts from the same findings. Costs add the helpers' $0.38. <b>Live, fresh Opus merge</b> (Part 2) runs its own 16 helpers, then hands their reports to one fresh Opus subagent: cost and time are the whole run.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. Merge time is the merge alone; for the two live rows it is the whole run."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with the live baseline · One task, 5 runs per setup", EXPL), 2600),
    "v4-opus-team": (page(
        "Big review: a small Opus team is clean but thin",
        "buildbot 85-page doc check, v4 Part 3 · an idea from Reddit · mean of 5 runs",
        [section("Haiku swarm or small Opus team", "every claim judged blind against the code", [
            {"name": "16 Haiku helpers", "models": "Opus + Haiku", "small": "live baseline (Part 1)", "kind": "haiku", "time": 4.3,
             "cost": 2.24, "split": [("opus", 1.85), ("haiku", 0.38)],
             "quality": ["Real errors: 85 per run", "False claims: 5.4"]},
            {"name": "16 Haiku + fresh merge", "models": "Opus + Haiku", "small": "saved reports (Part 1c)", "kind": "haiku", "time": 3.9,
             "cost": 2.92, "split": [("opus", 2.54), ("haiku", 0.38)], "delta": "+31%",
             "quality": ["Real errors: 99 per run", "False claims: 1.4"]},
            {"name": "Small Opus team", "models": "Opus + 3 Opus", "small": "helpers at low effort", "kind": "opus", "time": 3.2,
             "cost": 3.75, "split": [("opus", 3.75)], "split_label": "lead $0.86 + helpers $2.89", "delta": "+68%",
             "quality": ["Real errors: 33 per run", "False claims: 0.4"]},
            {"name": "Opus alone", "models": "Opus, no subagents", "small": "v2, 2 runs, re-scored", "kind": "opus", "time": 6.7,
             "cost": 4.81, "split": [("opus", 4.81)], "delta": "+115%",
             "quality": ["Real errors: 37 and 40", "Same list, earlier runs"]},
         ], base="live baseline", time_label="Time", scale=55,
         quality_label="Real errors ↑ · false claims ↓")],
        ["<b>Real errors:</b> mean per run, judged blind claim by claim against the code. <b>False claims:</b> reported errors the blind check showed were wrong.",
         "<b>Small Opus team:</b> the same wording as the baseline with <i>use opus</i>, 3 page groups of about 28 pages, and each helper started at low effort (checked in every transcript). It found all 20 planted errors in every run, but few of the real ones.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. The fresh merge's time is the merge alone."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with the live baseline · One task", EXPL), 2350),
    "v4-review-loop": (page(
        "Coding: a Haiku review loop didn't pay",
        "4 buildbot coding tasks, v4 Part 4 · Haiku does the work, Opus reviews it once · 5 runs per task, same days",
        [section("Haiku reviewing Haiku before the Opus review", "per round of the four tasks", [
            {"name": "Haiku, then Opus review", "models": "Haiku + Opus", "small": "v3's setup, re-run", "kind": "haiku", "time": 15.3,
             "cost": 1.56, "split": [("haiku", 0.36), ("opus", 1.20)],
             "quality": ["Care points: 26 of 30", "Tests all pass: 13 of 15 runs"]},
            {"name": "+ 2 Haiku reviews first", "models": "Haiku + Opus", "small": "then the same Opus review", "kind": "haiku", "time": 35.6,
             "cost": 1.31, "split": [("haiku", 0.25), ("opus", 1.06)], "delta": "−16%",
             "quality": ["Care points: 24 of 30", "Tests all pass: 11 of 15 runs"]},
         ], base="baseline", time_label="Time per round", scale=200,
         quality_label="Care ↑ · tests ↑")],
        ["<b>Care points:</b> what the hidden tests don't check (a database index, flagging a symptom that couldn't be reproduced, a release note, the bugs found in a code review), judged blind. <b>Tests all pass:</b> runs passing every hidden test on the three coding tasks.",
         "<b>What the Haiku reviews did:</b> they added the missing release note in 2 of 5 runs and found a missed review bug in 3 of 4, but they also rewrote a working endpoint in 3 of 5 runs, which then failed the hidden test (9 of 13 checks), and once turned an honest \"couldn't reproduce\" into a confident cause.",
         "<b>Cost split:</b> green is Haiku, blue is Opus. The whole cost gap is on one task (56) and is run-to-run spread: both setups had one very costly Opus rewrite there."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with Haiku, then Opus review · 20 runs per setup", EXPL), 2150),
    "v4-part1b": (page(
        "Big review: one sentence in the merge cut false claims to 1.4",
        "buildbot 85-page doc check, v4 Parts 1b to 1d · the same 16 saved Haiku reports per run, merged again · 5 runs each",
        [section("Who merges the 16 helper reports, and how", "whole-setup cost: merge plus the helpers' $0.38", [
            {"name": "Live baseline", "models": "Opus + Haiku", "small": "Part 1: Opus merges as it goes", "kind": "haiku",
             "cost": 2.24, "split": [("opus", 1.85), ("haiku", 0.38)],
             "quality": ["Real errors: 85 per run", "Range 73-103 · false claims 5.4"]},
            {"name": "Opus + the skill's sentence", "models": "Opus + Haiku", "small": "drop what you can't confirm", "kind": "haiku",
             "cost": 2.92, "split": [("opus", 2.54), ("haiku", 0.38)], "delta": "+31%",
             "quality": ["Real errors: 99 per run", "Range 88-112 · false claims 1.4"]},
            {"name": "Opus, same wording", "models": "Opus + Haiku", "small": "without that sentence", "kind": "haiku",
             "cost": 2.39, "split": [("opus", 2.01), ("haiku", 0.38)], "delta": "+7%",
             "quality": ["Real errors: 107 per run", "Range 95-129 · false claims 9.4"]},
            {"name": "Opus, gentle wording", "models": "Opus + Haiku", "small": "keep what you can't disprove", "kind": "haiku",
             "cost": 1.38, "split": [("opus", 0.99), ("haiku", 0.38)], "delta": "−38%",
             "quality": ["Real errors: 109 per run", "Range 99-130 · false claims 13.2"]},
            {"name": "Haiku + the sentence", "models": "Haiku only", "small": "medium effort", "kind": "solo",
             "cost": 0.72, "split": [("haiku", 0.72)], "split_label": "Haiku $0.38 helpers + $0.33 merge", "delta": "−68%",
             "quality": ["Real errors: 93 per run", "Range 52-125 · false claims 6.6"]},
            {"name": "Haiku + the sentence", "models": "Haiku only", "small": "xhigh effort", "kind": "solo",
             "cost": 1.68, "split": [("haiku", 1.68)], "split_label": "Haiku $0.38 helpers + $1.30 merge", "delta": "−25%",
             "quality": ["Real errors: 108 per run", "Range 95-127 · false claims 8.4"]},
            {"name": "Haiku, gentle wording", "models": "Haiku only", "small": "same saved reports", "kind": "solo",
             "cost": 0.47, "split": [("haiku", 0.47)], "split_label": "Haiku $0.38 helpers + $0.09 merge", "delta": "−79%",
             "quality": ["Real errors: 106 per run", "Range 93-126 · false claims 15.2"]},
            {"name": "No merge", "models": "Haiku only", "small": "the 16 reports joined as they are", "kind": "solo",
             "cost": 0.38, "split": [("haiku", 0.38)], "delta": "−83%",
             "quality": ["Real errors: 106 per run", "Range 92-126 · false claims 15.2"]},
         ], base="live baseline", scale=60)],
        ["<b>Setup:</b> in Part 1, 16 Haiku helpers checked 16 groups of pages and an Opus lead merged their reports, with my skill loaded. Here a fresh session merges the saved reports of one of those runs, with no helpers, so every setup starts from exactly the same findings.",
         "<b>The skill's sentence:</b> \"Check each finding against the code before keeping it, and drop what you can't confirm.\" The live lead had it from the skill; the other saved-report merges didn't.",
         "<b>Real errors:</b> mean per run, judged blind claim by claim against the code. Higher is better. <b>False claims:</b> errors a run reported that the blind check showed were wrong. Lower is better.",
         "<b>What it shows:</b> without a filter instruction, a merge keeps nearly everything the helpers reported. With the skill's sentence, a fresh Opus merge kept 99 real errors and only 1.4 false claims, beating the live merge on both counts in all 5 report sets, for about a third more cost. Haiku with the same sentence filtered about half its false claims (6.6 at medium effort, 8.4 at xhigh): a cheap middle ground, not a replacement.",
         "<b>Cost split:</b> blue is Opus, green is Haiku. The helpers' $0.38 is Part 1's mean; these runs reused their reports."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with the live baseline · One task, 5 runs per setup", EXPL), 3400),
    "v4-merge-task33": (page(
        "Big review, second task: the merge sentence helped less",
        "beets 80-page plugin docs check, v4 Part 5 · the same 16 saved Haiku reports per run, merged again · 4 runs each",
        [section("Who merges the 16 helper reports, and how", "whole-setup cost: merge plus that run's helpers ($0.38 mean)", [
            {"name": "Live baseline", "models": "Opus + Haiku", "small": "the Opus lead merges as it goes", "kind": "haiku",
             "cost": 2.16, "split": [("opus", 1.78), ("haiku", 0.38)],
             "quality": ["Real errors: 46 per run", "Range 39-51 · false claims 5.0"]},
            {"name": "Opus + the skill's sentence", "models": "Opus + Haiku", "small": "drop what you can't confirm", "kind": "haiku",
             "cost": 2.60, "split": [("opus", 2.22), ("haiku", 0.38)], "delta": "+20%",
             "quality": ["Real errors: 49 per run", "Range 39-52 · false claims 5.8"]},
            {"name": "Opus, same wording", "models": "Opus + Haiku", "small": "without that sentence", "kind": "haiku",
             "cost": 2.47, "split": [("opus", 2.09), ("haiku", 0.38)], "delta": "+14%",
             "quality": ["Real errors: 53 per run", "Range 40-61 · false claims 8.0"]},
            {"name": "No merge", "models": "Haiku only", "small": "the 16 reports joined as they are", "kind": "solo",
             "cost": 0.38, "split": [("haiku", 0.38)], "delta": "−82%",
             "quality": ["Real errors: 54 per run", "Range 39-66 · false claims 15.5"]},
         ], base="live baseline", scale=120, quality_label="Real errors ↑ · false claims ↓")],
        ["<b>Setup:</b> 16 Haiku helpers checked 16 groups of beets' plugin docs and an Opus lead merged their reports, with my skill loaded (live baseline). Then a fresh Opus session merged the same saved reports twice, with and without the skill's sentence: \"Check each finding against the code before keeping it, and drop what you can't confirm.\"",
         "<b>Real errors:</b> mean per run, judged blind claim by claim against the code. Higher is better. <b>False claims:</b> errors a run reported that the blind check showed were wrong. Lower is better.",
         "<b>What it shows:</b> on the buildbot docs check, the sentence cut false claims from 9.4 to 1.4 per run. Here it cut them from 8.0 to 5.8, and kept 92% of the real errors. Fewer false claims in 3 of 4 report sets, but not the half my rule asked for. Many of the false claims left were options the docs leave out: true, so they pass a code check, but the scoring counts a missing detail as false.",
         "<b>Cost split:</b> blue is Opus, green is Haiku."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with the live baseline · One task, 4 runs per setup", EXPL), 2620),
    "v5-split-beets": (page(
        "Splitting a big review, second codebase: more helpers still win",
        "beets 80-page plugin docs check, v5 Part 1 · estimated API cost per run, split by model · 4 runs each",
        [section("Fixed split, Opus lead", "Opus checks and merges the helpers' findings", [
            {"name": "1 Haiku helper", "models": "Opus + 1 Haiku", "small": "reads all 80 pages", "kind": "haiku", "time": 6.5,
             "cost": 1.43, "split": [("opus", 0.71), ("haiku", 0.72)],
             "quality": ["Real errors: 16 per run", "Range 9-23 · false claims 0"]},
            {"name": "4 Haiku helpers", "models": "Opus + 4 Haiku", "small": "~20 pages each", "kind": "haiku", "time": 4.2,
             "cost": 1.72, "split": [("opus", 1.02), ("haiku", 0.71)], "delta": "+20%",
             "quality": ["Real errors: 22 per run", "Range 16-27 · false claims 1.2"]},
            {"name": "8 Haiku helpers", "models": "Opus + 8 Haiku", "small": "~10 pages each", "kind": "haiku", "time": 3.7,
             "cost": 1.72, "split": [("opus", 1.28), ("haiku", 0.44)], "delta": "+20%",
             "quality": ["Real errors: 34 per run", "Range 29-40 · false claims 1.0"]},
            {"name": "16 Haiku helpers", "models": "Opus + 16 Haiku", "small": "~5 pages each", "kind": "haiku", "time": 3.9,
             "cost": 2.01, "split": [("opus", 1.66), ("haiku", 0.35)], "delta": "+40%",
             "quality": ["Real errors: 43 per run", "Range 39-45 · false claims 4.0"]},
         ], base="1 helper", scale=120, quality_label="Real errors ↑ · false claims ↓")],
        ["<b>Doc check:</b> read beets' 80 plugin documentation pages and list where they disagree with the code, such as a wrong default value. Only real errors, nothing planted.",
         "<b>Fixed split:</b> the pages are cut into groups of about equal size, the same groups in every run, and Opus is told to use exactly one helper per group, then check and merge their findings. Every counted run used exactly the helpers asked for.",
         "<b>Real errors:</b> mean per run, judged blind claim by claim against the code, out of a list of 108 known errors. Higher is better. <b>False claims:</b> errors a run reported that the blind check showed were wrong. Lower is better.",
         "<b>What it shows:</b> the same shape as on buildbot in v3. 16 helpers found 2.7 times what 1 helper found, for 40% more money, and the most real errors per dollar, narrowly (22 against 20 for 8 helpers).",
         "<b>Cost split:</b> each bar shows what went to each model. Blue is Opus, green is Haiku. Past 100k tokens per request Haiku costs 5 times more, which is almost all the Haiku cost with 1 helper and very little with 16.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of 4 runs. All 16 runs ran on one day."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with 1 helper · One task, 4 runs per setup", EXPL), 2680),
    "v5-code-side": (page(
        "A huge code side doesn't need smaller pieces",
        "Two docs checks of about 2,200 lines, v5 Part 2 · estimated API cost per run, split by model · 4 runs each",
        [section("beets, first quarter of the plugin docs", "light code side: each page checks against one plugin module", [
            {"name": "6 Haiku helpers", "models": "Opus + 6 Haiku", "small": "the skill's own count", "kind": "haiku", "time": 2.8,
             "cost": 1.21, "split": [("opus", 1.09), ("haiku", 0.13)],
             "quality": ["Real errors: 25.8 per run", "Range 24-28 · false claims 1.5"]},
            {"name": "16 Haiku helpers", "models": "Opus + 16 Haiku", "small": "the skill's cap", "kind": "haiku", "time": 3.0,
             "cost": 1.52, "split": [("opus", 1.35), ("haiku", 0.18)], "delta": "+25%",
             "quality": ["Real errors: 25.5 per run", "Range 20-29 · false claims 2.8"]},
         ], base="6 helpers", scale=150, quality_label="Real errors ↑ · false claims ↓"),
         section("mypy, the error-code pages", "heavy code side: about 50 lines of code per doc line", [
            {"name": "6 Haiku helpers", "models": "Opus + 6 Haiku", "small": "the skill's own count", "kind": "haiku", "time": 3.7,
             "cost": 1.40, "split": [("opus", 1.22), ("haiku", 0.18)],
             "quality": ["Real errors: 32.0 per run", "Range 29-37 · false claims 0.5"]},
            {"name": "16 Haiku helpers", "models": "Opus + 16 Haiku", "small": "the skill's cap", "kind": "haiku", "time": 4.1,
             "cost": 2.12, "split": [("opus", 1.85), ("haiku", 0.27)], "delta": "+51%",
             "quality": ["Real errors: 33.8 per run", "Range 32-35 · false claims 1.2"]},
         ], base="6 helpers", scale=150, quality_label="Real errors ↑ · false claims ↓")],
        ["<b>Doc check:</b> read a set of documentation pages and list where they disagree with the code. beets: 18 plugin pages, 2,089 lines, real errors only. mypy: the 3 error-code pages, 2,294 lines, with 20 errors I planted plus the real ones.",
         "<b>The question:</b> my skill gives each helper about 400 lines of docs, counting only the docs. On mypy each doc line needs far more code to check. If that makes 400 lines too much for one helper, 16 helpers should beat 6 by more on mypy than on beets.",
         "<b>Real errors:</b> mean per run, judged blind claim by claim against the code (planted errors count as real). Higher is better. <b>False claims:</b> errors a run reported that the blind check showed were wrong. Lower is better.",
         "<b>What it shows:</b> 16 helpers found no more than 6 on either task: 1.0 times as many on beets, 1.05 times on mypy, for 25% and 51% more money. 6 helpers, the skill's own count, were the best value on both.",
         "<b>Cost split:</b> each bar shows what went to each model. Blue is Opus, green is Haiku.",
         "<b>Wall time:</b> minutes from a run's first step to its last, from the transcripts, as a mean of 4 runs. All 16 runs ran on one day."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with 6 helpers · Two tasks, 4 runs per setup", EXPL), 2960),
    "v5-coupled": (page(
        "A coupled feature: same result, half the price",
        "One buildbot feature whose pieces depend on each other, v5 Part 3 · estimated API cost per run, split by model · 4 runs each",
        [section("Add a keep flag through every layer", "database, API, cleanup job, test fakes, docs", [
            {"name": "Opus alone", "models": "Opus, no subagents", "small": "subagents blocked", "kind": "opus", "time": 6.5,
             "cost": 1.95, "split": [("opus", 1.95)],
             "quality": ["Hidden tests: 17 of 17", "Care 4 of 4 · worst run $2.07"]},
            {"name": "Opus plus Haiku", "models": "Opus + 3-4 Haiku", "small": "the skill picks how many", "kind": "haiku", "time": 5.8,
             "cost": 1.57, "split": [("opus", 1.52), ("haiku", 0.05)], "delta": "−19%",
             "quality": ["Hidden tests: 17 of 17", "Care 4 of 4 · worst run $1.76"]},
            {"name": "Haiku, then Opus review", "models": "Haiku + Opus", "small": "one review at the end", "kind": "haiku", "time": 8.9,
             "cost": 0.93, "split": [("haiku", 0.55), ("opus", 0.38)], "delta": "−52%",
             "quality": ["Hidden tests: 17 of 17", "Care 4 of 4 · worst run $1.14"]},
            {"name": "A plan in chunks", "models": "Opus + Haiku", "small": "Haiku per chunk, Opus reviews each", "kind": "haiku", "time": 13.4,
             "cost": 1.96, "split": [("opus", 1.88), ("haiku", 0.08)], "delta": "+1%",
             "quality": ["Hidden tests: 17 of 17", "Care 4 of 4 · worst run $2.06"]},
         ], base="Opus alone", time_label="Work time per run", scale=130, quality_label="Tests ↑ · care ↑")],
        ["<b>The task:</b> add a flag that stops buildbot's cleanup job from deleting a build's logs and data. The cleanup and the API both need the database change, and existing tests break until the fakes are updated. The prompt names every new column, method and action.",
         "<b>Hidden tests and care:</b> mean per run. Care is 4 checks on the API spec, the docs and a release note. Every run also passed buildbot's whole unit suite, so this task didn't separate the setups on correctness. The difference is cost.",
         "<b>What it shows:</b> Haiku passed everything before any review, so neither the plan nor the reviews had much to fix. The plan ($0.96) and its chunk reviews ($0.92) cost about as much as Opus doing the whole job.",
         "<b>Cost split:</b> blue is Opus, green is Haiku.",
         "<b>Work time:</b> minutes from the transcripts, mean of 4 runs, leaving out stretches where a finished session sat idle waiting for an alarm it had set. With those, the four setups took 6.5, 12.6, 13.6 and 19.8 minutes."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with Opus alone · One task, 4 runs per setup", EXPL), 2720),
    "v5-review-prompt": (page(
        "A longer review prompt: it won once, then didn't carry over",
        "Haiku alone reviewing a commit with planted bugs, v5 Part 4 · only the prompt changes · means per review",
        [finds_section("First commit", "44-line helper class, 30 reviews per prompt", [
            {"name": "Plain", "adds": "list the real bugs, with file, line and reason", "share": 10 / 30, "found": "10 of 30", "false": "0", "cost": "$0.0052", "time": "18 s"},
            {"name": "Plus one line", "adds": "give a concrete failing scenario", "share": 16 / 30, "found": "16 of 30", "false": "0", "cost": "$0.0064", "time": "23 s"},
            {"name": "Full brief", "adds": "that line, plus what to look for and to run it", "share": 20 / 30, "found": "20 of 30", "false": "0", "cost": "$0.0077", "time": "30 s"},
         ], "Reviews that found the subtle bug"),
         finds_section("Second commit", "new cache feature, 6 files, 20 reviews per prompt", [
            {"name": "Plain", "adds": "same prompt as above", "share": 5 / 6, "found": "5.00 of 6", "false": "0.20", "cost": "$0.0117", "time": "37 s"},
            {"name": "Full brief", "adds": "same prompt as above", "share": 5.15 / 6, "found": "5.15 of 6", "false": "0.30", "cost": "$0.0158", "time": "43 s"},
         ], "Planted bugs found per review")],
        ["<b>First commit:</b> 3 planted bugs. Every review found the two easy ones, so the third, subtle one is the measure. My rule asked for 9 more finds than the plain prompt. The full brief got 10 more, the one line 6.",
         "<b>Second commit:</b> a test of whether that win carries over, with 6 new planted bugs. My rule asked for 0.75 more bugs per review. The full brief got 0.15 more.",
         "<b>What it shows:</b> a prompt that doubled the finds of one bug made almost no difference on the next commit. So it stays out of my skill.",
         "<b>One caveat:</b> Haiku found 5 of the 6 bugs almost every time with either prompt, so there was little room left to improve.",
         "<b>Typical time:</b> the median, from a run's start to its finished review. Every run used only Haiku."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Two commits, scored blind, rules fixed before the runs", EXPL), 2960),
    "v6-mode3": (page(
        "Handing code to Haiku: it saves if the job is big enough",
        "Three buildbot features, v6 · estimated API cost per run, split by model · 4 runs each",
        [section("A bigger feature", "a keep flag through the database, API, cleanup job and docs", [
            {"name": "Opus alone", "models": "Opus, no subagents", "small": "plain prompt, no skill", "kind": "opus", "time": 6.5,
             "cost": 1.95, "split": [("opus", 1.95)],
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $2.07"]},
            {"name": "The skill's mode 3", "models": "Opus + Haiku", "small": "Opus brief, Haiku, Opus review", "kind": "haiku", "time": 9.2,
             "cost": 1.29, "split": [("opus", 0.53), ("haiku", 0.40), ("opus", 0.36)], "split_label": "Opus $0.89 + Haiku $0.40", "delta": "−34%",
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $1.51"]},
         ], base="Opus alone", time_label="Work time per run", scale=130, quality_label="Tests ↑"),
         section("A small option", "a report setting that skips short builds", [
            {"name": "Opus alone", "models": "Opus, no subagents", "small": "plain prompt, no skill", "kind": "opus", "time": 3.7,
             "cost": 0.85, "split": [("opus", 0.85)],
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $1.02"]},
            {"name": "The skill's mode 3", "models": "Opus + Haiku", "small": "Opus brief, Haiku, Opus review", "kind": "haiku", "time": 4.4,
             "cost": 0.66, "split": [("opus", 0.47), ("haiku", 0.03), ("opus", 0.16)], "split_label": "Opus $0.63 + Haiku $0.03", "delta": "−22%",
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $0.69"]},
         ], base="Opus alone", time_label="Work time per run", scale=130, quality_label="Tests ↑"),
         section("A small endpoint", "list the builds running on a worker", [
            {"name": "Opus alone", "models": "Opus, no subagents", "small": "plain prompt, no skill", "kind": "opus", "time": 2.1,
             "cost": 0.64, "split": [("opus", 0.64)],
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $0.73"]},
            {"name": "The skill's mode 3", "models": "Opus + Haiku", "small": "Opus brief, Haiku, Opus review", "kind": "haiku", "time": 5.3,
             "cost": 0.8, "split": [("opus", 0.52), ("haiku", 0.04), ("opus", 0.24)], "split_label": "Opus $0.76 + Haiku $0.04", "delta": "+24%",
             "quality": ["All tests passed: 4 of 4 runs", "Worst run $0.85"]},
         ], base="Opus alone", time_label="Work time per run", scale=130, quality_label="Tests ↑")],
        ["<b>The skill's mode 3:</b> Opus reads the code and writes a brief (the first blue part), Haiku does the work (green), then Opus reviews it (the second blue part). My earlier figures for Haiku then review left out the brief.",
         "<b>What it shows:</b> the brief costs about $0.50 whatever the feature, and the review $0.16 to $0.36. When Opus alone needs only $0.64, there's nothing left to save.",
         "<b>Tests:</b> hidden tests, buildbot's whole unit suite, and checks on docs, API spec and release note. Every run passed everything, so the difference is cost.",
         "<b>Bigger feature:</b> the Opus alone runs are v5's, from 5 and 6 days earlier, on the same Claude Code version.",
         "<b>Work time:</b> minutes from the transcripts, mean of 4 runs, leaving out stretches where a finished session sat idle."],
        [],
        "Costs are API list prices, a proxy for subscription usage · Percentages compare with Opus alone, no skill · 4 runs per setup", EXPL), 3560),
    "opus56-docs-check": (page(
        "Using the new skill: big docs checks for 11-35% less",
        "Check a big set of docs against the code on Opus 5.6, three projects · mean per run",
        [DOCS56_KEY,
         errors_section("buildbot", "85 pages, 5,987 lines of docs", [
             {"name": "Opus alone", "small": "3 runs", "real": 149.3, "clear": 118.3, "false": 1.7, "cost": 5.71, "split": [("opus", 5.71)]},
             {"name": "The new skill", "small": "Opus + 40 Haiku helpers · 3 runs", "real": 166.3, "clear": 120.7, "false": 1.7, "cost": 3.91, "split": [("opus", 2.45), ("haiku", 1.46)], "pick": True},
             {"name": "Sonnet alone", "small": "5 runs", "real": 121.0, "clear": 97.4, "false": 3.0, "cost": 3.10, "split": [("sonnet", 3.10)]},
             {"name": "The old skill", "small": "Opus + 16 Haiku helpers · 3 runs", "real": 169.0, "clear": 122.3, "false": 9.3, "cost": 6.86, "split": [("opus", 6.00), ("haiku", 0.86)]},
         ]),
         errors_section("beets", "80 pages, 8,331 lines of docs", [
             {"name": "Opus alone", "small": "3 runs", "real": 103.7, "clear": 58.3, "false": 5.7, "cost": 6.57, "split": [("opus", 6.57)]},
             {"name": "The new skill", "small": "Opus + 50 Haiku helpers · 3 runs", "real": 114.0, "clear": 52.0, "false": 5.0, "cost": 4.29, "split": [("opus", 2.48), ("haiku", 1.80)], "pick": True},
             {"name": "Sonnet alone", "small": "3 runs", "real": 66.0, "clear": 42.3, "false": 2.0, "cost": 3.77, "split": [("sonnet", 3.77)]},
             {"name": "The old skill", "small": "Opus + 16 Haiku helpers · 3 runs", "real": 113.7, "clear": 57.0, "false": 9.0, "cost": 7.24, "split": [("opus", 6.08), ("haiku", 1.16)]},
         ]),
         errors_section("mypy", "14 pages, 6,811 lines of docs", [
             {"name": "Opus alone", "small": "3 runs", "real": 34.0, "clear": 17.7, "false": 2.7, "cost": 3.41, "split": [("opus", 3.41)]},
             {"name": "The new skill", "small": "Opus + 46 Haiku helpers · 3 runs", "real": 51.0, "clear": 19.0, "false": 4.0, "cost": 3.05, "split": [("opus", 1.75), ("haiku", 1.31)], "pick": True},
         ])],
        ["<b>How the new skill delegates:</b> Opus splits the pages into groups, which are batches of about 300 lines (25 groups at most). Two Haiku helpers check each group separately, because they often find different errors. So buildbot's 20 groups make 40 helpers. Opus waits for all of them, then checks their findings through a small script that shows only the lines it needs.",
         "<b>Why it's cheaper:</b> with the old skill, one helper checked each group and Opus then read most of the material again itself. Now Haiku does more of the work and Opus reads much less: on buildbot, Opus's part fell from $6.00 to $2.45.",
         "<b>Real errors:</b> wrong or outdated statements in the docs, checked against the code by a blind Opus 5.5 judge. <b>Wrong claims:</b> reported errors that weren't errors.",
         "<b>The new skill was tuned on buildbot and beets,</b> and it took five versions. Its runs there used the last draft before release. The mypy runs used the published version. Sonnet alone and the old skill weren't run on mypy."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, "github.com/Manuele-T/claude-model-router · December 2026"), 4870),
    "opus56-vs-55": (page(
        "5.5 against 5.6: fewer tokens, more errors found, higher cost",
        "The same big docs check on four models: 85 pages of buildbot's docs against the code · mean per run, each model alone",
        [key56("Opus 5.5", "Opus 5.6", "Sonnet 5.5", "Sonnet 5.6"),
         panels([
             ("Real errors found", "more is better", [("Opus 5.5", 30.3, "30"), ("Opus 5.6", 149.3, "149"), ("Sonnet 5.5", 51.5, "about 52*"), ("Sonnet 5.6", 121, "121")]),
             ("Est. API cost", "less is better", [("Opus 5.5", 4.43, "$4.43"), ("Opus 5.6", 5.71, "$5.71"), ("Sonnet 5.5", 2.53, "$2.53"), ("Sonnet 5.6", 3.10, "$3.10")]),
             ("Steps", "each step sends the whole conversation again", [("Opus 5.5", 79, "79"), ("Opus 5.6", 12, "12"), ("Sonnet 5.5", 66, "66"), ("Sonnet 5.6", 27, "27")]),
             ("Text read per step", "characters", [("Opus 5.5", 6, "6k"), ("Opus 5.6", 119, "119k"), ("Sonnet 5.5", 9, "9k"), ("Sonnet 5.6", 44, "44k")]),
             ("Total tokens", "new, re-read from cache and written", [("Opus 5.5", 11.0, "11.0M"), ("Opus 5.6", 2.4, "2.4M"), ("Sonnet 5.5", 11.1, "11.1M"), ("Sonnet 5.6", 5.1, "5.1M")]),
             ("New tokens read", "the expensive kind: up to 40 times the cached price", [("Opus 5.5", 218, "218k"), ("Opus 5.6", 570, "570k"), ("Sonnet 5.5", 271, "271k"), ("Sonnet 5.6", 540, "540k")]),
         ])],
        ["<b>What it shows:</b> 5.6 reads in a few big batches, 5.5 in many small ones. So 5.6 re-reads the conversation far less, but takes in about twice as much new text or more, and new text is what costs. Prices per token are the same for both versions.",
         "<b>Real errors:</b> wrong or outdated statements in the docs, checked against the code by a blind Opus 5.5 judge.",
         "<b>Runs:</b> Opus 3 and 3, Sonnet 2 and 5, all at medium effort. *Sonnet 5.5 ran on an older Claude Code and was scored against a shorter list of errors, so its bars are only a rough guide. Opus 5.5 also had a higher limit before the conversation is summarised, which may add to its re-reading."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 3560),
    "opus56-delegation-old-skill": (page(
        "Using the old skill: cheaper on Opus 5.5, not on 5.6",
        "The skill I made for 5.5, run on both versions, against Opus alone · mean per run",
        [key56("Opus 5.5", "Opus 5.6", "Haiku 5.5"),
         delegation_section("A big docs check", "85 pages of buildbot's docs", [
             ("5.5", "Opus 5.5 alone", "30 real errors · 3 runs", 4.43, 0, 4.43, ""),
             ("5.5", "Opus 5.5 + 16 Haiku helpers", "old skill · 88 real errors · 5 runs", 1.85, 0.38, 2.24, "49% cheaper"),
             ("5.6", "Opus 5.6 alone", "149 real errors · 3 runs", 5.71, 0, 5.71, ""),
             ("5.6", "Opus 5.6 + 16 Haiku helpers", "old skill · 169 real errors · 3 runs", 6.00, 0.86, 6.86, "20% more expensive"),
         ]),
         delegation_section("Coding with Haiku helpers", "five buildbot jobs added up", [
             ("5.5", "Opus 5.5 alone", "2 to 7 runs per job", 4.25, 0, 4.25, ""),
             ("5.5", "Opus 5.5 + Haiku helpers", "old skill · 4 to 7 runs per job", 3.32, 0.13, 3.45, "19% cheaper"),
             ("5.6", "Opus 5.6 alone", "3 to 5 runs per job", 4.00, 0, 4.00, ""),
             ("5.6", "Opus 5.6 + Haiku helpers", "old skill · 3 to 5 runs per job", 3.82, 0.19, 4.02, "about the same"),
         ]),
         delegation_section("Haiku writes the code, Opus reviews it", "three buildbot features added up", [
             ("5.5", "Opus 5.5 alone", "4 runs per job", 3.43, 0, 3.43, ""),
             ("5.5", "Opus 5.5 brief, Haiku, review", "old skill · 4 runs per job", 2.29, 0.46, 2.75, "20% cheaper"),
             ("5.6", "Opus 5.6 alone", "3 runs per job", 3.05, 0, 3.05, ""),
             ("5.6", "Opus 5.6 brief, Haiku, review", "old skill · 3 runs per job", 3.53, 0.40, 3.93, "29% more expensive"),
         ])],
        ["<b>How the old skill delegates a docs check:</b> Opus splits the pages into up to 16 groups. A group is a batch of pages, and one Haiku helper checks each batch against the code. Then Opus checks every finding against the code, and it can open as much as it likes.",
         "<b>How it delegates coding:</b> either Haiku helpers do small pieces for Opus, or Opus writes a brief, Haiku writes all the code and Opus reviews it.",
         "<b>Why it stopped saving money on the docs check:</b> Opus 5.5 left most of the reading to the helpers. Opus 5.6 read most of the material again itself, about 16 times as much text as 5.5 in the same setup. So the same reading was paid for twice.",
         "<b>The new skill</b> fixes this for big docs checks only. It has its own chart.",
         "<b>Versions:</b> most 5.5 runs used an older Claude Code, so part of the difference could come from that."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 4860),
    "opus56-delegation-new-skill": (page(
        "Using the new skill: delegating saves money again on 5.6",
        "The skill I made for 5.6, on Opus 5.6, against Opus alone and the old skill · big docs checks · mean per run",
        [key56("Opus 5.6", "Haiku 5.5"),
         delegation_section("buildbot", "85 pages, the same docs check as in the old skill's chart", [
             ("5.6", "Opus 5.6 alone", "149 real errors · 3 runs", 5.71, 0, 5.71, ""),
             ("5.6", "Opus 5.6 + 16 Haiku helpers", "old skill · 169 real errors · 3 runs", 6.00, 0.86, 6.86, "20% more expensive"),
             ("5.6", "Opus 5.6 + 40 Haiku helpers", "new skill · 166 real errors · 3 runs", 2.45, 1.46, 3.91, "32% cheaper"),
         ], cost_max=7.24),
         delegation_section("beets", "80 pages", [
             ("5.6", "Opus 5.6 alone", "104 real errors · 3 runs", 6.57, 0, 6.57, ""),
             ("5.6", "Opus 5.6 + 16 Haiku helpers", "old skill · 114 real errors · 3 runs", 6.08, 1.16, 7.24, "10% more expensive"),
             ("5.6", "Opus 5.6 + 50 Haiku helpers", "new skill · 114 real errors · 3 runs", 2.48, 1.80, 4.29, "35% cheaper"),
         ], cost_max=7.24),
         delegation_section("mypy", "14 long pages, old skill not run", [
             ("5.6", "Opus 5.6 alone", "34 real errors · 3 runs", 3.41, 0, 3.41, ""),
             ("5.6", "Opus 5.6 + 46 Haiku helpers", "new skill · 51 real errors · 3 runs", 1.75, 1.31, 3.05, "11% cheaper"),
         ], cost_max=7.24)],
        ["<b>How the new skill delegates:</b> Opus splits the pages into groups, which are batches of about 300 lines (25 groups at most). Two Haiku helpers check each group separately, because they often find different errors. So buildbot's 20 groups make 40 helpers. Opus waits for all of them, then checks their findings through a small script that shows only the lines it needs.",
         "<b>Why 300 lines:</b> Haiku costs five times as much once it goes over 100k tokens. Small groups mostly keep it under that.",
         "<b>What changed:</b> the old skill used one helper per group, and Opus could open as much as it liked while checking. On buildbot, Opus took in 590k new tokens that way. With the new skill it's 196k.",
         "<b>Coding isn't here</b> because the new skill doesn't delegate it. It leaves coding to Opus alone.",
         "<b>Opus 5.5 isn't here</b> because I only ran the new skill on 5.6, the model it's made for.",
         "<b>The extra errors</b> compared with Opus alone are mostly minor ones. I tuned the skill on buildbot and beets, not on mypy."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 4160),
    "opus56-coding-delegation": (page(
        "Coding on 5.6: with Haiku, same tests passed, higher cost",
        "Three buildbot features added up · Opus alone, or Haiku writes the code and Opus briefs and reviews · mean per run",
        [key56("Opus 5.5", "Opus 5.6", "Haiku 5.5"),
         passed_section("Does the code work?", "one dot per run, filled if it passed", [
             ("Opus 5.5 alone", "4 runs per feature", 12, 12),
             ("Opus 5.5 + Haiku", "old skill · 4 runs per feature", 12, 12),
             ("Opus 5.6 alone", "3 runs per feature", 9, 9),
             ("Opus 5.6 + Haiku", "old skill · 3 runs per feature", 9, 9),
         ]),
         reading_cost_section("What Opus reads, and what it costs", "the same runs", [
             ("5.5", "Opus 5.5 alone", "4 runs per feature", 173, "", 3.43, 0, 3.43, ""),
             ("5.5", "Opus 5.5 + Haiku", "old skill · 4 runs per feature", 147, "15% less", 2.29, 0.46, 2.75, "20% cheaper"),
             ("5.6", "Opus 5.6 alone", "3 runs per feature", 244, "", 3.05, 0, 3.05, ""),
             ("5.6", "Opus 5.6 + Haiku", "old skill · 3 runs per feature", 257, "5% more", 3.53, 0.40, 3.93, "29% more"),
         ])],
        ["<b>Tests:</b> a run passes if it gets everything right: 9 to 17 hidden tests per feature, buildbot's whole test suite of about 6,440 tests, and 2 to 4 checks on things like docs, API spec and release note. All 42 runs passed. I didn't compare how well the code is written here.",
         "<b>Why it doesn't pay on 5.6:</b> Opus has to understand the project twice, once to write the brief for Haiku and once to review the result. On 5.6 that takes as much reading as doing the whole job, so you pay for the job and for Haiku on top.",
         "<b>What I did about it:</b> the new skill leaves coding to Opus alone. For cheaper coding I'd use Sonnet 5.6 alone.",
         "<b>Versions:</b> the 5.5 runs used an older Claude Code, so part of the difference could come from that."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 3570),
    "opus56-coding": (page(
        "Coding: Sonnet 5.6 passed the same tests for far less",
        "15 coding jobs in two open source projects, each model alone · Sonnet cost 27-56% of what Opus did",
        [key56("Sonnet 5.6", "Opus 5.6"),
         pairs_section("buildbot", "five ordinary jobs", [
             ("Change a default setting", "with docs and a release note", 0.10, "5 of 5", 0.26, "3 of 3"),
             ("Review a commit", "3 planted bugs, all found every time", 0.06, "5 of 5", 0.12, "3 of 3"),
             ("Fix a bug far from its symptom", "", 0.21, "5 of 5", 0.80, "5 of 5"),
             ("Add a fast API endpoint", "", 0.49, "5 of 5", 1.26, "3 of 3"),
             ("A big feature", "database, API, cleanup and docs", 0.70, "5 of 5", 1.57, "3 of 3"),
         ]),
         pairs_section("beets", "five ordinary jobs", [
             ("Change a default setting", "with docs", 0.11, "5 of 5", 0.20, "3 of 3"),
             ("Review a commit", "3 planted bugs, all found every time", 0.12, "5 of 5", 0.27, "3 of 3"),
             ("Fix a real bug far from its symptom", "", 0.24, "5 of 5", 0.68, "3 of 3"),
             ("Add a fast API endpoint", "", 0.29, "5 of 5", 0.57, "3 of 3"),
             ("A big feature", "database, command, API and docs", 0.70, "5 of 5", 1.77, "3 of 3"),
         ]),
         pairs_section("Harder jobs", "two on buildbot, three on beets", [
             ("A cache with a hidden race", "buildbot", 0.27, "5 of 5*", 0.93, "5 of 5"),
             ("A lock that can wait forever", "buildbot", 1.95, "5 of 5", 5.14, "3 of 3"),
             ("A vague bug report", "beets", 0.55, "2 of 2*", 1.18, "1 of 1"),
             ("Two scripts at once", "beets", 0.72, "2 of 2", 1.59, "1 of 1"),
             ("Change how data is stored", "beets", 0.91, "2 of 2*", 2.19, "1 of 1"),
         ])],
        ["<b>What the tests don't show:</b> on the race and the lock, most Opus runs handled a side effect that every Sonnet run left in. Sonnet often warned about it. The scores come from hidden tests, and for the reviews from the planted bugs found.",
         "<b>*Unfair tests:</b> I dropped four tests for every model after Sonnet 5.6 failed them. They rejected solutions that work, or asked for more than the job did. With them, Sonnet gets 4 of 5 on the race, 0 of 2 on the vague bug and 1 of 2 on the storage job.",
         "<b>Few runs:</b> 1 to 5 per job, so small differences don't show. All of it is Python, at medium effort."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 5340),
    "opus56-tricky-coding": (page(
        "Three tricky coding jobs: Sonnet went from 0 of 6 to 6 of 6",
        "Same jobs, same hidden tests, same Claude Code version · one dot per run, filled if it was fully right",
        [key56("Opus 5.5", "Opus 5.6", "Sonnet 5.5", "Sonnet 5.6"),
         tricky_section(["Vague bug report", "Two scripts at once", "Data storage"], [
             ("Opus 5.5", "1 run per job", [(1, 1), (0, 1), (1, 1)], 5.48),
             ("Opus 5.6", "1 run per job", [(1, 1), (1, 1), (1, 1)], 4.96),
             ("Sonnet 5.5", "2 runs per job", [(0, 2), (0, 2), (0, 2)], 1.42),
             ("Sonnet 5.6", "2 runs per job", [(2, 2), (2, 2), (2, 2)], 2.17),
         ])],
        ["<b>The jobs, all on beets:</b> a script that sometimes shows old data, for several reasons. Two scripts that lose each other's changes. A change in how data is stored, where old libraries must be converted exactly once.",
         "<b>What it shows:</b> Sonnet 5.5 fixed what I asked for, but missed what else depended on it. Sonnet 5.6 read more of the project first, got everything right, and cost about half as much again. That's still less than half of Opus.",
         "<b>Few runs:</b> one or two per job is a hint, not proof. Three unfair tests are left out for every model. With them, Sonnet 5.6 gets 3 of 6."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 2300),
    "opus56-sonnet-docs": (page(
        "Docs checks: Sonnet at high effort about matches Opus",
        "Two big docs checks on 5.6, each model alone, plus the new skill · mean per run",
        [DOCS56_KEY,
         errors_section("buildbot", "85 pages, 5,987 lines of docs", [
             {"name": "Sonnet, medium effort", "small": "5 runs", "real": 121.0, "clear": 97.4, "false": 3.0, "cost": 3.10, "split": [("sonnet", 3.10)]},
             {"name": "Sonnet, high effort", "small": "3 runs", "real": 147.3, "clear": 114.0, "false": 2.3, "cost": 4.19, "split": [("sonnet", 4.19)]},
             {"name": "Sonnet, xhigh effort", "small": "1 run", "real": 166, "clear": 120, "false": 3.0, "cost": 4.72, "split": [("sonnet", 4.72)]},
             {"name": "Opus, medium effort", "small": "3 runs", "real": 149.3, "clear": 118.3, "false": 1.7, "cost": 5.71, "split": [("opus", 5.71)]},
             {"name": "The new skill", "small": "Opus + 40 Haiku helpers · 3 runs", "real": 166.3, "clear": 120.7, "false": 1.7, "cost": 3.91, "split": [("opus", 2.45), ("haiku", 1.46)], "pick": True},
         ], cost_max=8.24),
         errors_section("beets", "80 pages, 8,331 lines of docs", [
             {"name": "Sonnet, medium effort", "small": "3 runs", "real": 66.0, "clear": 42.3, "false": 2.0, "cost": 3.77, "split": [("sonnet", 3.77)]},
             {"name": "Sonnet, high effort", "small": "3 runs", "real": 112.7, "clear": 57.7, "false": 3.0, "cost": 5.03, "split": [("sonnet", 5.03)]},
             {"name": "Sonnet, xhigh effort", "small": "1 run", "real": 123, "clear": 64, "false": 7.0, "cost": 8.24, "split": [("sonnet", 8.24)]},
             {"name": "Opus, medium effort", "small": "3 runs", "real": 103.7, "clear": 58.3, "false": 5.7, "cost": 6.57, "split": [("opus", 6.57)]},
             {"name": "The new skill", "small": "Opus + 50 Haiku helpers · 3 runs", "real": 114.0, "clear": 52.0, "false": 5.0, "cost": 4.29, "split": [("opus", 2.48), ("haiku", 1.80)], "pick": True},
         ], cost_max=8.24)],
        ["<b>What it shows:</b> at medium effort Sonnet finds less than Opus. At high effort it finds about as much, for about three quarters of the cost. The new skill is still cheaper than that on both projects.",
         "<b>Real errors:</b> wrong or outdated statements in the docs, checked against the code by a blind Opus 5.5 judge. <b>Wrong claims:</b> reported errors that weren't errors.",
         "<b>The new skill:</b> Opus splits the pages into batches of about 300 lines, two Haiku helpers check each batch, then Opus checks what they found.",
         "<b>xhigh</b> has one run per project, so it's only a hint."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 4290),
    "opus56-coding-split": (page(
        "Coding on 5.6: Haiku writes, Opus reviews, 62% cheaper",
        "Three buildbot jobs added up · no brief from Opus, only one small review at the end · mean of 3 runs per job",
        [key56("Opus 5.6", "Sonnet 5.6", "Haiku 5.5"),
         setups_section("What it costs", "every run passed every fair test", [
             ("Opus alone", "", [("Opus 5.6", 7.97)], 7.97, ""),
             ("Sonnet, then an Opus review", "", [("Sonnet 5.6", 3.27), ("Opus 5.6", 2.08)], 5.36, "33% cheaper"),
             ("Sonnet alone", "", [("Sonnet 5.6", 3.27)], 3.27, "59% cheaper"),
             ("Haiku, then an Opus review", "Haiku plans, then works in 4 to 8 short sessions", [("Haiku 5.5", 0.39), ("Opus 5.6", 2.63)], 3.02, "62% cheaper"),
         ]),
         dots_section("Side effects the prompt doesn't mention", "one dot per run, filled if handled", ["Setup", "A stale cache", "A lock that can wait forever"], [
             ("Opus alone", "", [(4, 5), (2, 3)]),
             ("Sonnet, then an Opus review", "", [(3, 3), (1, 3)]),
             ("Sonnet alone", "", [(0, 3), (0, 3)]),
             ("Haiku, then an Opus review", "", [(3, 3), (0, 3)]),
         ])],
        ["<b>The jobs:</b> a fast API endpoint, a big feature across the database, API and docs, and a lock that can wait forever. The lock is 64% of what Opus alone costs. The stale cache is a fourth, smaller job, and its cost isn't in the bars.",
         "<b>How it works:</b> your prompt goes straight to Haiku, which plans the job in chunks. Each chunk gets a new session, so none passes 100k tokens, where Haiku costs five times as much. Then Opus gets the changes and a limited look at the rest.",
         "<b>What the tests don't show:</b> each side effect is a new problem the fix can cause somewhere else. On the lock, Opus alone is still the safest.",
         "<b>Keep in mind:</b> one project, few runs, and it isn't in the skill yet. It's also slower than Opus alone.",
         "<b>Code quality:</b> no clear difference between Opus alone, Sonnet alone and Haiku with a review. It has its own charts. I didn't score Sonnet with a review."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 3650),
    "opus56-quality-1-api": (quality_page(
        "Code quality, test 1: a new API endpoint", "Count a builder's finished builds by result, and stay fast with millions of builds", [
            ("Opus 5.6", "Opus 5.6", 4.83, (5.00, 5.00, 4.33, 5.00), ("$1.26", "", "1.1M", "2.0 min"), "clean code, only tiny remarks about names and where a test goes."),
            ("Sonnet 5.6", "Sonnet 5.6", 4.67, (4.67, 5.00, 4.00, 5.00), ("$0.50", "", "0.8M", "1.8 min"), "almost as clean. Small slips, like an unclear name or a missing test."),
            ("Haiku 5.5 + Opus review", "Haiku 5.5", 3.75, (4.00, 3.00, 3.33, 4.67), ("$0.48", "Haiku $0.08 + Opus $0.40", "3.0M", "4.7 min"), "the code works, but the tests repeat the same block five to seven times. Two of three runs left the new function out of the docs.")]), 3000),
    "opus56-quality-2-feature": (quality_page(
        "Code quality, test 2: a bigger feature", "Let people mark a build as \"keep\", so the cleanup never deletes its logs", [
            ("Opus 5.6", "Opus 5.6", 4.83, (5.00, 5.00, 4.33, 5.00), ("$1.57", "", "1.0M", "2.5 min"), "clean code that follows the project's own way of doing things."),
            ("Sonnet 5.6", "Sonnet 5.6", 4.17, (4.00, 4.33, 3.33, 5.00), ("$0.69", "", "1.3M", "2.3 min"), "good, but it wrote its own filter code when the project already has a function for that."),
            ("Haiku 5.5 + Opus review", "Haiku 5.5", 3.92, (4.00, 4.00, 3.67, 4.00), ("$0.78", "Haiku $0.12 + Opus $0.67", "4.7M", "7.2 min"), "in two of three runs, filtering by \"keep\" loads every build first, which is slow on a big database.")]), 3000),
    "opus56-quality-3-cache": (quality_page(
        "Code quality, test 3: a cache", "Stop asking the database for the same projects again and again", [
            ("Opus 5.6", "Opus 5.6", 4.25, (4.00, 4.33, 3.67, 5.00), ("$0.91", "", "0.6M", "1.5 min"), "good, but it put the default cache size in a second place."),
            ("Sonnet 5.6", "Sonnet 5.6", 4.42, (4.00, 5.00, 4.00, 4.67), ("$0.25", "", "0.3M", "0.8 min"), "the shortest code. But all three runs miss a hidden problem: with several servers, the cache can show old data. The tests and the score don't count that."),
            ("Haiku 5.5 + Opus review", "Haiku 5.5", 3.92, (3.33, 4.00, 3.67, 4.67), ("$0.52", "Haiku $0.06 + Opus $0.46", "2.4M", "4.8 min"), "it handles the hidden problem, but with more code than needed. The new function isn't in the docs.")]), 3070),
    "opus56-quality-4-lock": (quality_page(
        "Code quality, test 4: a hard lock bug", "A build that needs several places can wait forever while smaller ones pass it", [
            ("Opus 5.6", "Opus 5.6", 2.25, (1.67, 3.33, 2.00, 2.00), ("$5.14", "", "4.6M", "15 min"), "far too much code, about 820 new lines, and hard to follow. But it's the only one that solves a hidden problem, in two of three runs."),
            ("Sonnet 5.6", "Sonnet 5.6", 3.33, (2.67, 4.00, 3.67, 3.00), ("$2.08", "", "5.4M", "9 min"), "about half the code, still hard to follow in places. It misses the hidden problem."),
            ("Haiku 5.5 + Opus review", "Haiku 5.5", 3.75, (3.33, 4.00, 3.67, 4.00), ("$1.76", "Haiku $0.20 + Opus $1.56", "6.3M", "18 min"), "the shortest fix, not counting its tests, and the fewest serious remarks. It misses the hidden problem too.")]), 3070),
    "opus56-review-effect": (page(
        "What one Opus review changes in Haiku's and Sonnet's code",
        "Four buildbot coding jobs, 3 runs each · the same code before and after one small Opus 5.6 review",
        [dots_section("Haiku's code: does it work?", "one dot per run, filled if it passed every fair test", ["Job", "Before the review", "After the review"], [
             ("A fast API endpoint", "", [(3, 3), (3, 3)]),
             ("A big feature", "database, API, cleanup and docs", [(3, 3), (3, 3)]),
             ("A stale cache", "", [(0, 3), (3, 3)]),
             ("A lock that can wait forever", "", [(0, 3), (3, 3)]),
         ]),
         dots_section("Side effects the prompt doesn't mention", "filled if handled", ["Code and job", "Before the review", "After the review"], [
             ("Haiku, stale cache", "", [(0, 3), (3, 3)]),
             ("Haiku, lock", "", [(3, 3, "*"), (0, 3)]),
             ("Sonnet, stale cache", "", [(0, 3), (3, 3)]),
             ("Sonnet, lock", "", [(0, 3), (1, 3)]),
         ])],
        ["<b>Haiku needs the review on harder jobs.</b> On the lock it failed 13 of 35 hidden tests in every run, because it only fixed half of the problem. Opus did the other half.",
         "<b>*The lock with Haiku:</b> the side effect only appears once the job is finished, so Haiku's half didn't have it yet. Opus's own fix brought it in.",
         "<b>Sonnet's code</b> passed every fair test before the review too. On the API endpoint the review changed nothing in all 3 runs.",
         "<b>Cost of the review per job:</b> $0.40 to $1.56 on Haiku's code and $0.35 to $1.25 on Sonnet's. The lock costs the most.",
         "<b>Keep in mind:</b> one project and 3 runs per job, and I knew both side effects when I wrote the review prompt."],
        [], "Costs are API list prices, a proxy for subscription usage", EXPL, FOOT56), 3440),
}


def main():
    out_dir = Path(sys.argv[1]).resolve()
    names = sys.argv[2:] or list(CHARTS)
    with tempfile.TemporaryDirectory() as work:
        for name in names:
            doc, height = CHARTS[name]
            src = Path(work) / f"{name}.html"
            src.write_text(doc, encoding="utf-8")
            prof = Path(work) / f"profile-{name}"
            prof.mkdir()
            subprocess.run(["firefox", "--headless", "--no-remote", "--profile", str(prof),
                            "--screenshot", str(out_dir / f"{name}.png"),
                            f"--window-size={WIDTH},{height}", src.as_uri()],
                           check=True, capture_output=True, timeout=120)
            print(name, "done")


if __name__ == "__main__":
    main()
