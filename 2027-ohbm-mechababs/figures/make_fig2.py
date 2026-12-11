#!/usr/bin/env python3
"""Generate Figure 2: a BIDS study, one of its derivatives, and one job's con-duct record, from campaign c8.

Trees are the real c8 delivery (hub asmacdo/study-ds000001-c8 and
asmacdo/ds000001-FreeSurfer-8.2.0-c8, branch c8-preview), trimmed for legibility.
Style follows ReproNim/containers-artwork's STAMPED BIDS-study panel.
The third column embeds the stock `con-duct plot` of that job's usage record
(data/c8-ds000001-sub-01_usage.jsonl), rendered to SVG beforehand.

Usage: make_fig2.py OUT.svg DUCT_PLOT.svg
"""
import base64
import sys
from xml.sax.saxutils import escape

W, H = 1400, 640
DARK, BAND, CONNECT, PANEL, NOTE = "#333333", "#b3b3b3", "#ffe5b8", "#e6e6e6", "#4d4d4d"
GREEN = "#6aa84f"
MONO = "'Latin Modern Mono Prop', 'DejaVu Sans Mono', monospace"
SANS = "'Latin Modern Sans Demi Cond', 'Droid Sans', sans-serif"
NOTEF = "'Latin Modern Sans', 'Droid Sans', sans-serif"

ROW, FS, INDENT = 29, 19, 24

# (indent, text, kind) kind: plain | sub (subdataset) | ours (the derivative we add) | linked (connector source, not a subdataset) | dim
STUDY = [
    (0, "study-ds000001/", "plain"),
    (1, "dataset_description.json", "plain"),
    (1, "README.md", "plain"),
    (1, "sourcedata/", "plain"),
    (2, "ds000001/", "sub"),
    (1, "derivatives/", "plain"),
    (2, "MRIQC-0.16.1/", "sub"),
    (2, "fMRIPrep-21.0.1/", "sub"),
    (2, "FreeSurfer-8.2.0+ds000001+c8/", "ours"),
    (1, ".mechababs/campaigns/c8/", "plain"),
    (2, "campaign.yaml", "plain"),
    (2, "bids-app-configs/\u00a0\u00a0\u00a0clusters/", "plain"),
    (2, "pyproject.toml\u00a0\u00a0\u00a0uv.lock", "plain"),
]
DERIV = [
    (0, "FreeSurfer-8.2.0+ds000001+c8/", "plain"),
    (1, "sub-01/", "plain"),
    (1, "code/", "plain"),
    (1, "containers/", "sub"),
    (1, "sourcedata/raw/", "sub"),
    (1, "logs/sub-01/", "linked"),
    (2, "…_usage.jsonl\u00a0\u00a0\u00a0…_info.json", "plain"),
]
STUDY_NOTES = [
    "Raw data and every derivative are separate DataLad datasets,",
    "linked as subdatasets. mechababs adds its derivative beside",
    "the existing ones and records its campaign: configurations and",
    "the locked environment, each step a datalad run commit.",
]
DERIV_NOTES = [
    "Each BABS job is a datalad run commit here: the command,",
    "the container and the exact inputs. con-duct records each",
    "job's resource use under logs/.",
]


def sub_icon(x, y, s=22):
    """A rounded square with a curved arrow: the artwork's subdataset marker."""
    return (
        f'<g transform="translate({x},{y})">'
        f'<rect x="0" y="0" width="{s}" height="{s}" rx="4" fill="#f2f2f2" stroke="#9b9b9b" stroke-width="1.2"/>'
        f'<path d="M{s*0.2},{s*0.72} C{s*0.25},{s*0.3} {s*0.6},{s*0.22} {s*0.74},{s*0.5}" '
        f'fill="none" stroke="{GREEN}" stroke-width="{s*0.14}" stroke-linecap="round"/>'
        f'<path d="M{s*0.58},{s*0.5} L{s*0.86},{s*0.42} L{s*0.82},{s*0.74} Z" fill="{GREEN}"/>'
        "</g>"
    )


def stack_icon(x, y, label, w=96):
    """The artwork's dataset glyph: a labeled diamond over two chevrons."""
    h = w * 0.36
    out = [f'<g transform="translate({x},{y})">']
    for i, dy in enumerate((h * 0.95, h * 0.62)):
        out.append(
            f'<path d="M0,{dy} L{w/2},{dy+h*0.55} L{w},{dy} L{w},{dy+h*0.28} '
            f'L{w/2},{dy+h*0.83} L0,{dy+h*0.28} Z" fill="{DARK}"/>'
        )
    out.append(f'<path d="M0,{h*0.5} L{w/2},0 L{w},{h*0.5} L{w/2},{h} Z" fill="{DARK}"/>')
    out.append(
        f'<text x="{w/2}" y="{h*0.5+6}" text-anchor="middle" font-family="{SANS}" '
        f'font-size="17" fill="#ffffff">{escape(label)}</text></g>'
    )
    return "".join(out)


def panel(x, y, w, title, rows, notes, glyph):
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{H-y-14}" fill="{PANEL}"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="46" fill="{DARK}"/>',
        f'<text x="{x+14}" y="{y+32}" font-family="{SANS}" font-size="26" fill="#ffffff">{escape(title)}</text>',
        stack_icon(x + w - 110, y + 54, glyph),
    ]
    ty = y + 82
    anchors = {}
    for ind, text, kind in rows:
        tx = x + 16 + ind * INDENT
        if kind in ("sub", "ours", "linked"):
            fill = BAND if kind == "sub" else CONNECT
            out.append(f'<rect x="{tx-6}" y="{ty-21}" width="{x+w-tx-6}" height="{ROW-3}" fill="{fill}"/>')
            if kind != "linked":
                out.append(sub_icon(x + w - 34, ty - 20))
        out.append(f'<text x="{tx}" y="{ty}" font-family="{MONO}" font-size="{FS}" fill="#000000">{escape(text)}</text>')
        anchors[text] = (tx, ty)
        ty += ROW
    ny = ty + 10
    out.append(f'<rect x="{x+12}" y="{ny}" width="{w-24}" height="{len(notes)*20+16}" fill="#ffffff" stroke="{NOTE}" stroke-width="1.5"/>')
    out.append(f'<rect x="{x+12}" y="{ny}" width="14" height="{len(notes)*20+16}" fill="{NOTE}"/>')
    out.append(f'<text x="{x+19}" y="{ny+len(notes)*10+14}" text-anchor="middle" font-family="{SANS}" font-size="20" fill="#ffffff">!</text>')
    for i, line in enumerate(notes):
        out.append(
            f'<text x="{x+34}" y="{ny+24+i*20}" font-family="{NOTEF}" font-style="italic" '
            f'font-size="15" fill="#000000">{escape(line)}</text>'
        )
    return out, anchors


DUCT_BULLETS = [
    ("exit 0 after 2 h 29 min", True),
    ("peak memory 28.4 GB", True),
    ("CPU 145% of 2 cores, on average", True),
    ("8,843 samples of every process in the job", False),
    ("the exact command line", False),
    ("host CPUs, memory and OS", False),
    ("the scheduler's environment (SLURM_*)", False),
    ("stdout and stderr", False),
]


def duct_panel(x, y, w, plot_path):
    with open(plot_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    pw = w - 20
    ph = pw * 0.75
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{H-y-14}" fill="{PANEL}"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="46" fill="{DARK}"/>',
        f'<text x="{x+14}" y="{y+32}" font-family="{SANS}" font-size="26" fill="#ffffff">Job record (con-duct)</text>',
        f'<rect x="{x+10}" y="{y+58}" width="{pw}" height="{ph}" fill="#ffffff"/>',
        f'<image x="{x+10}" y="{y+58}" width="{pw}" height="{ph}" '
        f'href="data:image/svg+xml;base64,{b64}" preserveAspectRatio="xMidYMid meet"/>',
    ]
    by = y + 58 + ph + 34
    for text, bold in DUCT_BULLETS:
        weight = ' font-weight="bold"' if bold else ""
        out.append(f'<circle cx="{x+22}" cy="{by-6}" r="4" fill="{DARK}"/>')
        out.append(
            f'<text x="{x+34}" y="{by}" font-family="{NOTEF}" font-size="17"{weight} '
            f'fill="#000000">{escape(text)}</text>'
        )
        by += 26
    return out


def main(path, plot_path):
    left_x, left_w, right_x, right_w, top = 14, 508, 548, 438, 14
    duct_x, duct_w = 1012, 374
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    ]
    lp, la = panel(left_x, top, left_w, "BIDS study", STUDY, STUDY_NOTES, "study")
    rp, ra = panel(right_x, top, right_w, "Derivative", DERIV, DERIV_NOTES, "deriv.")
    # connector: from our derivative's row in the study to the derivative panel
    _, oy = la["FreeSurfer-8.2.0+ds000001+c8/"]
    parts += lp + rp + duct_panel(duct_x, top, duct_w, plot_path)
    # connector: from the derivative's logs/ row to the con-duct panel
    _, ly = ra["logs/sub-01/"]
    parts.append(
        f'<path d="M{right_x+right_w-6},{ly-8} C{right_x+right_w+14},{ly-8} {duct_x-14},{top+90} {duct_x},{top+90}" '
        f'fill="none" stroke="{CONNECT}" stroke-width="12"/>'
    )
    parts.append(
        f'<path d="M{left_x+left_w-6},{oy-8} C{left_x+left_w+16},{oy-8} {right_x-20},{top+90} {right_x},{top+90}" '
        f'fill="none" stroke="{CONNECT}" stroke-width="12"/>'
    )
    parts.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
