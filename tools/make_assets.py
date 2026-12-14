"""Generate the README images in assets/: the hero transcript, the session diagram and the logo.

Each comes in a light and a dark variant. Edit the content or the colours here, then run:

    python3 tools/make_assets.py assets
"""
import sys
from pathlib import Path
from xml.sax.saxutils import escape

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

THEMES = {
    "light": dict(text="#1f2328", muted="#656d76", panel="#f6f8fa",
                  talk="#8250df", real="#1a7f37", ran="#9a6700",
                  k="#cf222e", s="#0a3069", f="#6639ba", n="#0550ae"),
    "dark": dict(text="#e6edf3", muted="#8b949e", panel="#161b22",
                 talk="#a371f7", real="#3fb950", ran="#d29922",
                 k="#ff7b72", s="#a5d6ff", f="#d2a8ff", n="#79c0ff"),
}

MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"

W, GUTTER, PAD = 860, 158, 16
LINE, TOP = 20, 12           # line height and inner padding of a block
ROW = 34                     # height of a "you" row

# (kind, gutter title, gutter caption, lines); a line is a list of (class, text)
SCRIPT = [
    ("you", "you decide."),
    ("talk", "conversation", "never ran, in no file", [
        [("m", "# ~talk")],
        [("t", "decided  = {"), ("s", '"payout_timing"'), ("t", ": "), ("s", '"T+2_rolling"'), ("t", "}")],
        [("t", "rejected = {"), ("s", '"on_capture"'), ("t", ": "),
         ("s", '"we\'d pay sellers before the PSP pays us"'), ("t", "}")],
        [("t", "next_up  = payouts_out")],
        [("k", "yield"), ("t", " to(you)")],
    ]),
    ("you", "real: the Money class and its tests."),
    ("real", "on disk", "an excerpt of the file", [
        [("m", "# ~real: examples/payments-sketch/money.py  (lines 4-9 of 21)")],
        [("f", "@dataclass"), ("t", "(frozen="), ("n", "True"), ("t", ")")],
        [("k", "class"), ("t", " "), ("f", "Money"), ("t", ":")],
        [("s", '    """An amount in minor units (cents). Never a float."""')],
        [],
        [("t", "    amount: "), ("n", "int")],
        [("t", "    currency: "), ("n", "str")],
    ]),
    ("ran", "really ran", "output, word for word", [
        [("m", "# ~ran: python3 -m pytest -q -p no:cacheprovider examples/payments-sketch")],
        [("t", "..." + " " * 71 + "[100%]")],
        [("t", "3 passed in 0.22s")],
    ]),
]


def hero(theme: str) -> str:
    c = THEMES[theme]
    parts, y = [], 6
    for item in SCRIPT:
        group = ["<g>"]
        if item[0] == "you":
            group.append(f'<text class="note muted" x="{GUTTER - 18}" y="{y + 22}" text-anchor="end">you</text>')
            group.append(f'<text class="said" x="{GUTTER + PAD}" y="{y + 22}">{escape(item[1])}</text>')
            y += ROW
        else:
            kind, title, caption, lines = item
            height = len(lines) * LINE + 2 * TOP
            dash = ' stroke-dasharray="5 4"' if kind == "talk" else ""
            group.append(f'<rect x="{GUTTER + 0.5}" y="{y + 0.5}" width="{W - GUTTER - 1}" height="{height - 1}" '
                         f'rx="6" fill="{c["panel"]}" stroke="{c[kind]}"{dash}/>')
            group.append(f'<text class="note" x="{GUTTER - 18}" y="{y + TOP + 14}" text-anchor="end" '
                         f'fill="{c[kind]}" font-weight="600">{escape(title)}</text>')
            group.append(f'<text class="caption muted" x="{GUTTER - 18}" y="{y + TOP + 32}" '
                         f'text-anchor="end">{escape(caption)}</text>')
            for index, line in enumerate(lines):
                if not line:
                    continue
                spans = "".join(
                    f'<tspan class="{cls}"' + (f' fill="{c[kind]}"' if cls == "m" else "") + f'>{escape(text)}</tspan>'
                    for cls, text in line)
                group.append(f'<text class="code" xml:space="preserve" x="{GUTTER + PAD}" '
                             f'y="{y + TOP + 14 + index * LINE}">{spans}</text>')
            y += height + 10
        group.append("</g>")
        parts.append("\n  ".join(group))
    height = y + 2

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-labelledby="t">
<title id="t">A code-talk session. A block marked ~talk logs a decision. After the user says "real", a block marked ~real shows a file on disk and a block marked ~ran quotes the test run.</title>
<style>
  .code {{ font: 13px {MONO}; fill: {c["text"]}; white-space: pre; }}
  .note {{ font: 13px {SANS}; }}
  .caption {{ font: 11.5px {SANS}; }}
  .said {{ font: 500 14px {SANS}; fill: {c["text"]}; }}
  .muted {{ fill: {c["muted"]}; }}
  .m {{ font-weight: 600; }}
  .k {{ fill: {c["k"]}; }} .s {{ fill: {c["s"]}; }} .f {{ fill: {c["f"]}; }} .n {{ fill: {c["n"]}; }}
</style>
  {chr(10).join("  " + p for p in parts).strip()}
</svg>
'''


def logo(theme: str) -> str:
    c = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="code-talk">
  <path d="M16 8H48a10 10 0 0 1 10 10V40a10 10 0 0 1-10 10H28L17 59V50H16a10 10 0 0 1-10-10V18a10 10 0 0 1 10-10Z"
        fill="none" stroke="{c["text"]}" stroke-width="2.5" stroke-linejoin="round"/>
  <g fill="none" stroke-width="3.5" stroke-linecap="round">
    <path d="M17 21H45" stroke="{c["talk"]}" stroke-dasharray="4.5 6"/>
    <path d="M17 29.5H41" stroke="{c["real"]}"/>
    <path d="M17 38H33" stroke="{c["ran"]}"/>
  </g>
</svg>
'''


def flow(theme: str) -> str:
    """Three boxes in a row, talk -> real -> ran, and a line back to talk."""
    c = THEMES[theme]
    boxes = [("talk", 40, "~talk", "sketch, decide, log"),
             ("real", 340, "~real", "write the files"),
             ("ran", 640, "~ran", "quote the run")]
    bw, bh, top = 180, 64, 34
    mid = top + bh / 2
    out = []
    for kind, x, name, caption in boxes:
        dash = ' stroke-dasharray="5 4"' if kind == "talk" else ""
        out.append(f'<rect x="{x + 0.5}" y="{top + 0.5}" width="{bw - 1}" height="{bh - 1}" rx="8" '
                   f'fill="{c["panel"]}" stroke="{c[kind]}" stroke-width="1.5"{dash}/>')
        out.append(f'<text class="name" x="{x + bw / 2}" y="{top + 28}" text-anchor="middle" fill="{c[kind]}">{escape(name)}</text>')
        out.append(f'<text class="cap muted" x="{x + bw / 2}" y="{top + 47}" text-anchor="middle">{escape(caption)}</text>')
    for x1, x2, label in [(228, 332, "you say real"), (528, 632, "run it")]:
        out.append(f'<path class="line" d="M{x1} {mid}H{x2 - 2}" marker-end="url(#tip)"/>')
        out.append(f'<text class="cap" x="{(x1 + x2) / 2}" y="{mid - 9}" text-anchor="middle" fill="{c["text"]}">{label}</text>')
    low = top + bh + 34
    out.append(f'<path class="line" d="M730 {top + bh + 6}V{low - 8}a8 8 0 0 1 -8 8H138a8 8 0 0 1 -8 -8V{top + bh + 8}" marker-end="url(#tip)"/>')
    out.append(f'<text class="cap" x="430" y="{low + 19}" text-anchor="middle" fill="{c["text"]}">back to sketching</text>')
    height = low + 30
    body = "\n  ".join(out)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-labelledby="t">
<title id="t">A session starts in ~talk. When you say real it moves to ~real, where files are written, then to ~ran, where the run is quoted, and then back to ~talk.</title>
<defs>
  <marker id="tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
    <path d="M1 1L9 5L1 9" fill="none" stroke="{c["muted"]}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  </marker>
</defs>
<style>
  .name {{ font: 600 14px {MONO}; }}
  .cap {{ font: 12.5px {SANS}; }}
  .muted {{ fill: {c["muted"]}; }}
  .line {{ fill: none; stroke: {c["muted"]}; stroke-width: 1.5; }}
</style>
  {body}
</svg>
'''


for theme in THEMES:
    (OUT / f"hero-{theme}.svg").write_text(hero(theme))
    (OUT / f"logo-{theme}.svg").write_text(logo(theme))
    (OUT / f"flow-{theme}.svg").write_text(flow(theme))
    print(f"wrote hero-{theme}.svg, flow-{theme}.svg and logo-{theme}.svg")
