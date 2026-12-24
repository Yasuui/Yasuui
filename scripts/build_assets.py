#!/usr/bin/env python3
"""Build the profile README artwork: every SVG in assets/, in a dark and a light theme.

One file owns the design tokens, copy and layout, so the README art stays consistent
and can be rebuilt after any change:

    python3 scripts/build_assets.py              # writes assets/
    python3 scripts/build_assets.py --cadd PATH  # refresh the CADD sparkline from a
                                                 # cadd-watch checkout's data/snapshots

Constraints of GitHub's README renderer (images are served through camo as <img>):
no external fonts, no scripts, no links inside the SVG. CSS and SMIL animation work.
Every looping animation stops under prefers-reduced-motion.
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

SANS = "'Inter','SF Pro Display',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono',ui-monospace,Menlo,Consolas,'DejaVu Sans Mono',monospace"


@dataclass(frozen=True)
class Theme:
    name: str
    bg: str
    panel: str
    panel_hi: str
    stroke: str
    stroke_hi: str
    text: str
    muted: str
    faint: str
    accent: str
    accent_soft: str
    glow: float
    live: str
    build: str
    warn: str
    retired: str


DARK = Theme(
    name="dark", bg="#050608", panel="#0B0D12", panel_hi="#11141B", stroke="#1B1F29",
    stroke_hi="#2A3140", text="#F3F5F8", muted="#8B93A4", faint="#4A5163",
    accent="#5B8CFF", accent_soft="#2C4FC4", glow=0.55, live="#3DDC97",
    build="#F5B84B", warn="#FF6B6B", retired="#6B7385",
)
LIGHT = Theme(
    name="light", bg="#FFFFFF", panel="#F7F8FB", panel_hi="#FFFFFF", stroke="#E4E8EF",
    stroke_hi="#CBD3E0", text="#0A0C11", muted="#556070", faint="#A3ACBB",
    accent="#2F5BEA", accent_soft="#9DB4FF", glow=0.22, live="#0E9F63",
    build="#B7791F", warn="#D64545", retired="#8A93A3",
)
THEMES = (DARK, LIGHT)


def t(x: float, y: float, s: str, size: float, fill: str, *, weight: int = 400,
      family: str = SANS, anchor: str = "start", spacing: float = 0, opacity: float = 1,
      cls: str = "") -> str:
    attrs = [f'x="{x:g}"', f'y="{y:g}"', f'font-family="{family}"', f'font-size="{size:g}"',
             f'font-weight="{weight}"', f'fill="{fill}"']
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if spacing:
        attrs.append(f'letter-spacing="{spacing:g}"')
    if opacity != 1:
        attrs.append(f'opacity="{opacity:g}"')
    if cls:
        attrs.append(f'class="{cls}"')
    return f"<text {' '.join(attrs)}>{escape(s)}</text>"


def svg(w: int, h: int, title: str, desc: str, body: str, style: str = "") -> str:
    reduced = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-labelledby="title desc" fill="none">\n'
        f'<title id="title">{escape(title)}</title>\n<desc id="desc">{escape(desc)}</desc>\n'
        f"<style>{style}{reduced}</style>\n{body}\n</svg>\n"
    )


def chip(x: float, y: float, label: str, th: Theme, *, size: float = 15, pad: float = 12,
         h: float = 30, color: str | None = None, mono: bool = False) -> tuple[str, float]:
    """A rounded label. Width is estimated generously so fallback fonts never clip."""
    per = 0.62 if mono else 0.53
    w = len(label) * size * per + pad * 2
    c = color or th.muted
    out = (
        f'<rect x="{x:g}" y="{y:g}" width="{w:.1f}" height="{h:g}" rx="{h/2:g}" '
        f'fill="{th.panel_hi}" stroke="{th.stroke_hi}"/>'
        + t(x + pad, y + h / 2 + size * 0.36, label, size, c, weight=500,
            family=MONO if mono else SANS)
    )
    return out, w


def status_pill(x: float, y: float, label: str, color: str, th: Theme, *, pulse: bool) -> str:
    w = len(label) * 8.6 + 40
    dot = (f'<circle cx="{x+16}" cy="{y+14}" r="4" fill="{color}"/>'
           + (f'<circle cx="{x+16}" cy="{y+14}" r="4" fill="{color}" class="ping"/>' if pulse else ""))
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="28" rx="14" fill="{color}" fill-opacity="0.1" '
            f'stroke="{color}" stroke-opacity="0.35"/>{dot}'
            + t(x + 28, y + 19, label, 12.5, color, weight=600, family=MONO, spacing=0.6))


PING = ("@keyframes ping{0%{transform:scale(1);opacity:.7}80%,100%{transform:scale(3.2);opacity:0}}"
        ".ping{transform-box:fill-box;transform-origin:center;animation:ping 2.2s cubic-bezier(0,0,.2,1) infinite}")


def frame(w: int, h: int, th: Theme, *, glow_at: tuple[float, float] = (0.85, 0.1), rid: str = "g") -> str:
    gx, gy = glow_at
    return (
        f'<defs><radialGradient id="{rid}" cx="{gx}" cy="{gy}" r="0.75">'
        f'<stop offset="0" stop-color="{th.accent}" stop-opacity="{th.glow*0.42:.2f}"/>'
        f'<stop offset="1" stop-color="{th.accent}" stop-opacity="0"/></radialGradient></defs>'
        f'<rect width="{w}" height="{h}" rx="24" fill="{th.panel}"/>'
        f'<rect width="{w}" height="{h}" rx="24" fill="url(#{rid})"/>'
        f'<rect x="0.75" y="0.75" width="{w-1.5}" height="{h-1.5}" rx="23.25" stroke="{th.stroke}" stroke-width="1.5"/>'
    )


# ---------------------------------------------------------------- hero

def hero(th: Theme) -> str:
    W, H = 1200, 440
    dots = "".join(
        f'<circle cx="{x}" cy="{y}" r="1" fill="{th.faint}" opacity="0.35"/>'
        for x in range(640, 1180, 28) for y in range(36, 420, 28)
    )
    route = "M672 296 C 740 296 760 226 836 226 S 930 140 1004 140 S 1090 92 1140 92"
    nodes = [(672, 296, "workflow"), (836, 226, "agent"), (1004, 140, "evals"), (1140, 92, "prod")]
    node_svg = ""
    for i, (x, y, label) in enumerate(nodes):
        last = i == len(nodes) - 1
        col = th.live if last else th.accent
        node_svg += (
            f'<circle cx="{x}" cy="{y}" r="15" fill="{th.bg}" stroke="{col}" stroke-width="2"/>'
            f'<circle cx="{x}" cy="{y}" r="5" fill="{col}" class="beat" style="animation-delay:{i*0.9:.1f}s"/>'
            + t(x, y + 38 if i < 2 else y - 28, label, 15, th.muted, family=MONO, anchor="middle", weight=500)
        )
    # terminal card
    tx, ty = 672, 380
    lines = [
        ("$", "plan  slice-07.md", th.muted, ""),
        ("$", "codex review #42", th.muted, "  ✓ approved"),
        ("$", "ship --verified", th.muted, "  ✓ live"),
    ]
    term = (f'<rect x="{tx}" y="{ty-12}" width="472" height="58" rx="12" fill="{th.bg}" '
            f'stroke="{th.stroke_hi}"/>')
    # one line visible at a time, cycling: a calm "status ticker", not a busy console
    for i, (p, cmd, col, ok) in enumerate(lines):
        term += (
            f'<g class="tick" style="animation-delay:{i*3}s">'
            + t(tx + 20, ty + 23, p, 16, th.accent, family=MONO, weight=600)
            + t(tx + 40, ty + 23, cmd, 16, th.text, family=MONO, weight=500)
            + (t(tx + 40 + len(cmd) * 9.9, ty + 23, ok, 16, th.live, family=MONO, weight=600) if ok else "")
            + "</g>"
        )
    style = (
        "@keyframes beat{0%,100%{opacity:1}50%{opacity:.35}}"
        ".beat{animation:beat 3.6s ease-in-out infinite}"
        "@keyframes tick{0%{opacity:0;transform:translateY(6px)}4%,30%{opacity:1;transform:none}"
        "34%,100%{opacity:0;transform:translateY(-6px)}}"
        ".tick{opacity:0;animation:tick 9s ease-in-out infinite}"
        "@keyframes dash{to{stroke-dashoffset:-48}}.flow{animation:dash 2.4s linear infinite}"
        "@media (prefers-reduced-motion: reduce){.tick:first-of-type{opacity:1}}"
        + PING
    )
    pulse = (
        f'<circle r="5" fill="{th.accent}"><animateMotion dur="4.5s" repeatCount="indefinite" '
        f'keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".6 0 .4 1" path="{route}"/></circle>'
        f'<circle r="14" fill="{th.accent}" opacity="0.18"><animateMotion dur="4.5s" repeatCount="indefinite" '
        f'keyPoints="0;1" keyTimes="0;1" calcMode="spline" keySplines=".6 0 .4 1" path="{route}"/></circle>'
    )
    avail = (f'<circle cx="74" cy="92" r="4.5" fill="{th.live}"/>'
             f'<circle cx="74" cy="92" r="4.5" fill="{th.live}" class="ping"/>'
             + t(90, 97, "open to full-time roles · toronto, canada", 15, th.muted, family=MONO, weight=500))
    body = (
        frame(W, H, th, glow_at=(0.92, 0.05), rid="hg")
        + dots
        + avail
        + t(64, 184, "Yonis Diriye", 72, th.text, weight=700, spacing=-2.2)
        + t(66, 232, "AI automation developer", 28, th.accent, weight=600, spacing=-0.4)
        + t(66, 284, "I turn messy, real-world workflows into", 21, th.muted)
        + t(66, 314, "agentic software that ships, with the evals", 21, th.muted)
        + t(66, 344, "and guardrails to prove it works.", 21, th.muted)
        + f'<path d="{route}" stroke="{th.stroke_hi}" stroke-width="2"/>'
        + f'<path d="{route}" stroke="{th.accent}" stroke-width="2" stroke-dasharray="6 18" class="flow" opacity="0.8"/>'
        + node_svg + pulse + term
    )
    return svg(W, H, "Yonis Diriye, AI automation developer in Toronto",
               "A signal travels from a messy workflow through an agent and evals into production.",
               body, style)


# ---------------------------------------------------------------- project cards

CARD_W, CARD_H = 600, 300


def card_shell(th: Theme, *, title: str, kind: str, line1: str, line2: str,
               status: tuple[str, str, bool], chips: list[str], rid: str) -> str:
    label, color, pulse = status
    out = frame(CARD_W, CARD_H, th, glow_at=(1.0, 0.0), rid=rid)
    out += t(32, 54, kind, 13, th.faint, family=MONO, weight=600, spacing=1.4)
    out += status_pill(CARD_W - 32 - (len(label) * 8.6 + 40), 34, label, color, th, pulse=pulse)
    out += t(32, 98, title, 32, th.text, weight=700, spacing=-0.8)
    out += t(32, 132, line1, 17, th.muted)
    out += t(32, 156, line2, 17, th.muted)
    x = 32
    for c in chips:
        piece, w = chip(x, 250, c, th, size=13, pad=11, h=28)
        out += piece
        x += w + 8
    return out


def load_cadd_series(path: Path | None) -> list[tuple[date, float]]:
    cache = OUT / "data" / "cadd-supply.json"
    if path:
        rows = []
        for f in sorted(path.glob("*.json")):
            d = json.loads(f.read_text())
            rows.append((d["date"], float(d["supply"]["total"]["value"])))
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(rows, indent=1) + "\n")
    rows = json.loads(cache.read_text())
    return [(date.fromisoformat(d), v) for d, v in rows]


def fmt_m(v: float) -> str:
    return f"{v/1e6:.2f}M" if v < 1e7 else f"{v/1e6:.1f}M"


def card_cadd(th: Theme, series: list[tuple[date, float]]) -> str:
    out = card_shell(
        th, title="CADD Watch", kind="ONCHAIN DATA · OPEN SOURCE",
        line1="Daily, citable record of the Canadian-dollar",
        line2="stablecoin: supply, peg and liquidity.",
        status=("LIVE · DAILY", th.live, True),
        chips=["5 chains", "2-RPC agreement", "append-only data"], rid="gc",
    )
    # sparkline: x by real date, dashed where the record has gaps
    x0, x1, y0, y1 = 340, 568, 232, 176
    d0, d1 = series[0][0], series[-1][0]
    span = (d1 - d0).days or 1
    vmax = max(v for _, v in series) * 1.06
    pts = [(x0 + (d - d0).days / span * (x1 - x0), y0 - v / vmax * (y0 - y1)) for d, v in series]
    solid, dashed = "", ""
    for (a, pa), (b, pb) in zip(zip(series, pts), zip(series[1:], pts[1:])):
        seg = f"M{pa[0]:.1f} {pa[1]:.1f}L{pb[0]:.1f} {pb[1]:.1f}"
        if (b[0] - a[0]).days > 1:
            dashed += seg
        else:
            solid += seg
    area = (f"M{pts[0][0]:.1f} {y0}" + "".join(f"L{x:.1f} {y:.1f}" for x, y in pts)
            + f"L{pts[-1][0]:.1f} {y0}Z")
    lx, ly = pts[-1]
    out += (
        f'<defs><linearGradient id="ca" x1="0" y1="{y1}" x2="0" y2="{y0}" gradientUnits="userSpaceOnUse">'
        f'<stop stop-color="{th.accent}" stop-opacity="0.28"/><stop offset="1" stop-color="{th.accent}" stop-opacity="0"/>'
        f"</linearGradient></defs>"
        f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{th.stroke_hi}"/>'
        f'<path d="{area}" fill="url(#ca)"/>'
        f'<path d="{solid}" stroke="{th.accent}" stroke-width="2.5" stroke-linecap="round" class="draw"/>'
        f'<path d="{dashed}" stroke="{th.accent}" stroke-width="2" stroke-dasharray="3 5" stroke-linecap="round" opacity="0.7"/>'
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4.5" fill="{th.accent}"/>'
        f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="4.5" fill="{th.accent}" class="ping"/>'
        + t(x0, 198, fmt_m(series[0][1]), 13, th.muted, family=MONO, weight=500)
        + t(x1, 166, f"{fmt_m(series[-1][1])} CADD", 15, th.text, family=MONO, weight=600, anchor="end")
        + t(32, 206, "supply since the record began", 13, th.faint, family=MONO)
        + t(32, 228, f"{series[0][0]:%b %-d} → {series[-1][0]:%b %-d, %Y}", 15, th.muted, family=MONO, weight=500)
    )
    style = PING + "@keyframes draw{from{stroke-dashoffset:600}to{stroke-dashoffset:0}}.draw{stroke-dasharray:600;animation:draw 2.4s ease-out both}"
    return svg(CARD_W, CARD_H, "CADD Watch",
               f"Live daily onchain record of CADD. Supply grew from {fmt_m(series[0][1])} to {fmt_m(series[-1][1])} "
               f"between {series[0][0]} and {series[-1][0]}.", out, style)


def card_mapper(th: Theme) -> str:
    out = card_shell(
        th, title="Workflow Friction Mapper", kind="AI AGENT · NEXT.JS",
        line1="Describe a process, see where the time goes,",
        line2="and leave with one reversible change to try.",
        status=("LIVE", th.live, True),
        chips=["AI Gateway + rules fallback", "n8n export"], rid="gm",
    )
    steps = ["intake", "chase", "review", "approve", "send"]
    x, y = 292, 200
    gap = 66
    for i, s in enumerate(steps):
        cx = x + i * gap
        friction = s == "chase"
        col = th.warn if friction else th.accent
        if i:
            out += f'<line x1="{cx-gap+9}" y1="{y}" x2="{cx-9}" y2="{y}" stroke="{th.stroke_hi}" stroke-width="2"/>'
        out += f'<circle cx="{cx}" cy="{y}" r="9" fill="{th.bg}" stroke="{col}" stroke-width="2"/>'
        if friction:
            out += f'<circle cx="{cx}" cy="{y}" r="9" fill="none" stroke="{col}" stroke-width="2" class="ping"/>'
        out += t(cx, y + 32, s, 14, th.warn if friction else th.muted, family=MONO, anchor="middle", weight=500)
    out += t(300 + gap, y - 22, "▲ friction", 14, th.warn, family=MONO, anchor="middle", weight=600)
    return svg(CARD_W, CARD_H, "Workflow Friction Mapper",
               "A five-step workflow where the chasing step is flagged as friction.", out, PING)


def card_harness(th: Theme) -> str:
    out = card_shell(
        th, title="harness-grade", kind="DEV TOOL · TYPESCRIPT",
        line1="What Claude Code, Codex and Antigravity",
        line2="really load, and whether it is still true.",
        status=("OPEN SOURCE", th.live, False),
        chips=["CLI", "GitHub Action", "142 repos tested"], rid="gh",
    )
    # vercel/next.js AGENTS.md: 33,882 bytes, against each agent's limit (site/data/example.json)
    total = 33882
    for i, (name, kept) in enumerate([("claude", 33882), ("codex", 32768), ("antigravity", 24000)]):
        y = 178 + i * 22
        x0, w = 430, 138
        seen = w * kept / total
        out += t(x0 - 12, y + 6, name, 13, th.muted, family=MONO, anchor="end", weight=500)
        out += f'<rect x="{x0}" y="{y}" width="{seen:.1f}" height="11" rx="2" fill="{th.muted}"/>'
        if kept < total:
            out += (f'<rect x="{x0 + seen + 2:.1f}" y="{y}" width="{max(w - seen - 2, 2):.1f}" height="11" rx="2" '
                    f'fill="none" stroke="{th.accent}" stroke-width="1.5"/>')
    out += t(32, 214, "next.js AGENTS.md, by agent", 13, th.faint, family=MONO)
    return svg(CARD_W, CARD_H, "harness-grade",
               "How much of the next.js AGENTS.md file each coding agent keeps: Claude Code all of it, "
               "Codex 32,768 of 33,882 bytes, Antigravity 24,000.", out)


def card_hermes(th: Theme) -> str:
    out = card_shell(
        th, title="Hermes Community Skills", kind="OPEN SOURCE · PYTHON",
        line1="A registry for agent skills that shows where",
        line2="each one came from and how it was tested.",
        status=("4 ★ · REGISTRY", th.accent, False),
        chips=["provenance", "generated catalog", "CI-checked"], rid="gs",
    )
    rows = [("verified", th.live), ("schema-only", th.build), ("review", th.retired)]
    for i, (label, col) in enumerate(rows):
        y = 188 + i * 24
        out += (f'<rect x="316" y="{y-13}" width="140" height="8" rx="4" fill="{th.stroke_hi}"/>'
                f'<circle cx="474" cy="{y-9}" r="4" fill="{col}"/>'
                + t(486, y - 4, label, 14, col, family=MONO, weight=600))
    return svg(CARD_W, CARD_H, "Hermes Community Skills",
               "Three skill rows labelled verified, schema-only and review.", out)


# ---------------------------------------------------------------- how I ship

def ship_loop(th: Theme) -> str:
    W, H = 1200, 300
    steps = [
        ("01", "Plan", "one plan per slice,", "NOW.md tracks proof"),
        ("02", "Build", "Claude Code and Codex", "write the code"),
        ("03", "Cross-review", "each model reviews", "the other's PR"),
        ("04", "Guard", "hooks block main,", "force-push, secrets"),
        ("05", "Ship", "small PRs, CI green,", "preview → prod"),
        ("06", "Meter", "tokens, cost and", "latency per call"),
    ]
    x0, x1, ry = 100, 1100, 128
    gap = (x1 - x0) / (len(steps) - 1)
    dur = 9.0
    out = frame(W, H, th, glow_at=(0.5, 0.0), rid="gl")
    out += t(48, 60, "HOW I SHIP WITH AGENTS", 13, th.faint, family=MONO, weight=600, spacing=1.6)
    out += t(W - 48, 60, "nothing merges on one model's word", 14, th.muted, family=MONO, anchor="end")
    out += f'<line x1="{x0}" y1="{ry}" x2="{x1}" y2="{ry}" stroke="{th.stroke_hi}" stroke-width="2"/>'
    out += (f'<line x1="{x0}" y1="{ry}" x2="{x1}" y2="{ry}" stroke="{th.accent}" stroke-width="2" '
            f'class="rail" pathLength="1"/>')
    lit_css = ""
    for i, (n, name, c1, c2) in enumerate(steps):
        cx = x0 + i * gap
        on = 80 * i / (len(steps) - 1)  # % of the cycle when the rail reaches this station
        lit_css += (f"@keyframes l{i}{{0%,{max(on-0.1,0):.1f}%{{opacity:0}}{on+1.5:.1f}%,90%{{opacity:1}}96%,100%{{opacity:0}}}}"
                    f".l{i}{{opacity:0;animation:l{i} {dur}s linear infinite}}")
        out += (f'<circle cx="{cx:.1f}" cy="{ry}" r="18" fill="{th.bg}" stroke="{th.stroke_hi}" stroke-width="2"/>'
                f'<circle cx="{cx:.1f}" cy="{ry}" r="18" fill="{th.accent}" fill-opacity="0.12" stroke="{th.accent}" stroke-width="2" '
                f'class="l{i} lit"/>'
                + t(cx, ry + 5, n, 13, th.muted, family=MONO, anchor="middle", weight=600)
                + t(cx, ry + 62, name, 20, th.text, anchor="middle", weight=650)
                + t(cx, ry + 90, c1, 14.5, th.muted, anchor="middle")
                + t(cx, ry + 111, c2, 14.5, th.muted, anchor="middle"))
    style = (
        f"@keyframes rail{{0%{{stroke-dasharray:0 1;opacity:1}}80%,90%{{stroke-dasharray:1 0;opacity:1}}96%,100%{{stroke-dasharray:1 0;opacity:0}}}}"
        f".rail{{animation:rail {dur}s linear infinite}}"
        + lit_css
        + "@media (prefers-reduced-motion: reduce){.lit{opacity:1}.rail{stroke-dasharray:1 0}}"
    )
    return svg(W, H, "How I ship with agents",
               "Six stations: plan, build, cross-review, guard, ship and meter. A progress line runs across them.",
               out, style)


# ---------------------------------------------------------------- stack

def stack(th: Theme) -> str:
    W, H = 1200, 196
    groups = [
        ("BUILD", ["Next.js", "TypeScript", "Swift", "Python"]),
        ("DATA", ["Supabase", "Postgres RLS", "Dune", "JSON-RPC"]),
        ("AGENTS", ["Claude Code", "Codex", "AI SDK", "MCP"]),
        ("SHIP", ["Vercel", "AI Gateway", "GitHub Actions", "Linear"]),
    ]
    out = frame(W, H, th, glow_at=(0.0, 1.0), rid="gk")
    col_w = (W - 96) / len(groups)
    for gi, (label, items) in enumerate(groups):
        gx = 48 + gi * col_w
        out += t(gx, 56, label, 13, th.accent, family=MONO, weight=600, spacing=1.6)
        x, y = gx, 76
        for item in items:
            piece, w = chip(x, y, item, th, size=14.5, pad=12, h=32, color=th.text)
            if x + w > gx + col_w - 16:
                x, y = gx, y + 42
                piece, w = chip(x, y, item, th, size=14.5, pad=12, h=32, color=th.text)
            out += piece
            x += w + 8
    return svg(W, H, "Stack", "Build, data, agent and shipping tools I use daily.", out)


# ---------------------------------------------------------------- main

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cadd", type=Path, help="cadd-watch data/snapshots directory")
    args = ap.parse_args()
    series = load_cadd_series(args.cadd)
    OUT.mkdir(exist_ok=True)
    builders = {
        "hero": hero,
        "card-cadd-watch": lambda th: card_cadd(th, series),
        "card-friction-mapper": card_mapper,
        "card-harness-grade": card_harness,
        "card-hermes-skills": card_hermes,
        "ship-loop": ship_loop,
        "stack": stack,
    }
    for name, build in builders.items():
        for th in THEMES:
            (OUT / f"{name}-{th.name}.svg").write_text(build(th))
    print(f"wrote {len(builders) * len(THEMES)} files to {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    main()
