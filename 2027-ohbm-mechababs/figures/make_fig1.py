#!/usr/bin/env python3
"""Generate Figure 1: (A) BABS, one dataset x one app; (B) mechababs, many studies x one pipeline.

A: a source dataset is cloned with DataLad into one ephemeral job per subject
or session, where the app's container (ReproNim/containers) runs inside
datalad run, wrapped by con-duct; the jobs merge into one derivative.
B: mechababs takes many studies from OpenNeuro and one pipeline of app configs
agreed by consensus, runs a BABS run (A) per study x stage (MRIQC alone,
fMRIPrep waiting on FreeSurfer 8), and adds the derivatives to each study,
comparable across studies, to go back to OpenNeuro (dashed: not yet published).
Shares the dataset glyph and palette with make_fig2.py.

Usage: make_fig1.py OUT.svg LOGO_DIR
"""
import base64
import os
import sys
from xml.sax.saxutils import escape

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_fig2 import CONNECT, DARK, MONO, NOTE, NOTEF, PANEL, SANS, stack_icon  # noqa: E402

W, H = 1400, 1110


def logo(logo_dir, name, x, y, w, h):
    with open(os.path.join(logo_dir, name), "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    return (
        f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid meet" '
        f'href="data:image/svg+xml;base64,{b64}"/>'
    )


def text(x, y, s, size=22, family=SANS, anchor="middle", fill="#000000", style=""):
    st = f' font-style="{style}"' if style else ""
    return (
        f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" '
        f'font-size="{size}" fill="{fill}"{st}>{escape(s)}</text>'
    )


def arrow(x1, y, x2, label, sub=None):
    out = [
        f'<line x1="{x1}" y1="{y}" x2="{x2-16}" y2="{y}" stroke="{DARK}" stroke-width="6"/>',
        f'<path d="M{x2},{y} L{x2-22},{y-13} L{x2-22},{y+13} Z" fill="{DARK}"/>',
        text((x1 + x2) / 2, y - 16, label, size=24),
    ]
    if sub:
        out.append(text((x1 + x2) / 2, y + 34, sub, size=18, family=NOTEF, style="italic"))
    return out


def stacked_box(x, y, w, h, fill, copies=2, step=14, dash=None, stroke=NOTE):
    """A box with offset copies behind it, reading as 'many of these'."""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    out = []
    for i in range(copies, 0, -1):
        out.append(
            f'<rect x="{x+i*step}" y="{y-i*step}" width="{w}" height="{h}" rx="10" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"{d} opacity="{0.55 + 0.15*(copies-i)}"/>'
        )
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="2.5"{d}/>')
    return out


def part_label(x, y, letter, title):
    return [
        f'<rect x="{x}" y="{y}" width="46" height="46" rx="6" fill="{DARK}"/>',
        text(x + 23, y + 33, letter, size=30, fill="#ffffff"),
        text(x + 62, y + 33, title, size=28, anchor="start"),
    ]


def down_arrow(x, y1, y2):
    return [
        f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2-16}" stroke="{DARK}" stroke-width="6"/>',
        f'<path d="M{x},{y2} L{x-13},{y2-22} L{x+13},{y2-22} Z" fill="{DARK}"/>',
    ]


def part_a(logo_dir, top):
    p = part_label(20, top, "A", "BABS: one dataset × one app")
    p.append(logo(logo_dir, "babs_logo.svg", 432, top - 6, 58, 58))
    p.append(text(W - 20, top + 33, "github.com/PennLINC/babs", size=20, anchor="end", family=MONO))
    mid = top + 250
    # input
    p.append(stack_icon(65, top + 190, "raw", w=130))
    p.append(text(130, top + 310, "source dataset", size=22))
    p += arrow(215, mid, 395, "DataLad", "clone")
    # the jobs: one in detail, copies behind it
    jx, jy, jw, jh = 400, top + 96, 600, 330
    for i in (2, 1):
        p.append(
            f'<rect x="{jx+i*18}" y="{jy-i*18}" width="{jw}" height="{jh}" rx="12" fill="#ffffff" '
            f'stroke="{DARK}" stroke-width="2.5" stroke-dasharray="12 9" opacity="{0.5 + 0.2*(2-i)}"/>'
        )
    p.append(
        f'<rect x="{jx}" y="{jy}" width="{jw}" height="{jh}" rx="12" fill="#ffffff" '
        f'stroke="{DARK}" stroke-width="3" stroke-dasharray="12 9"/>'
    )
    p.append(text(jx + jw / 2, jy + 38, "one job per subject or session, each ephemeral", size=22, family=NOTEF, style="italic"))
    p.append(f'<rect x="{jx+24}" y="{jy+60}" width="{jw-48}" height="{jh-84}" rx="8" fill="{PANEL}"/>')
    p.append(f'<rect x="{jx+24}" y="{jy+60}" width="{jw-48}" height="42" rx="8" fill="{DARK}"/>')
    p.append(text(jx + jw / 2, jy + 89, "datalad run: command, inputs, container", size=20, fill="#ffffff"))
    p.append(logo(logo_dir, "repronim-containers-1-single.svg", jx + 60, jy + 118, 115, 115))
    p.append(text(jx + 118, jy + 262, "the app's container", size=19, family=NOTEF))
    p.append(text(jx + 118, jy + 284, "from ReproNim/containers", size=16, family=NOTEF, style="italic"))
    p.append(logo(logo_dir, "con-duct-logo.svg", jx + 360, jy + 126, 125, 108))
    p.append(text(jx + 422, jy + 262, "wrapped by con-duct", size=19, family=NOTEF))
    p.append(text(jx + 422, jy + 284, "resource use, stdout, stderr", size=16, family=NOTEF, style="italic"))
    # output: the jobs merge into one derivative
    p += arrow(jx + jw + 36, mid, 1215, "merge", "all jobs")
    p.append(stack_icon(1225, top + 190, "deriv.", w=130))
    p.append(text(1290, top + 310, "one derivative", size=22))
    return p


def part_b(logo_dir, top):
    p = part_label(20, top, "B", "mechababs: many studies × one pipeline")
    p.append(text(W - 20, top + 33, "github.com/con/mechababs", size=20, anchor="end", family=MONO))
    # one set of pipeline configs, agreed by consensus
    cx = 830
    p.append(f'<rect x="{cx-230}" y="{top+6}" width="460" height="48" rx="10" fill="{CONNECT}"/>')
    p.append(text(cx, top + 38, "one pipeline: app configs agreed by consensus", size=21))
    p += down_arrow(cx, top + 54, top + 98)
    # many studies in
    studies = ["ds000001", "ds000030", "ds003097"]
    for i, sid in enumerate(studies):
        y = top + 120 + i * 110
        p.append(stack_icon(40, y, "", w=70))
        p.append(text(124, y + 34, f"study-{sid}", size=17, anchor="start", family=NOTEF))
    p.append(text(80, top + 470, "⋮", size=34))
    p += arrow(270, top + 270, 395, "")
    # mechababs: a grid of BABS runs, one per study x pipeline stage
    mx, my, mw, mh = 400, top + 100, 600, 380
    p.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="12" fill="#f2f2f2" stroke="#4d4d4d" stroke-width="2.5"/>')
    stages = ["MRIQC", "FreeSurfer 8", "fMRIPrep"]
    bw, xs = 160, [mx + 24, mx + 222, mx + 416]
    for c, st in enumerate(stages):
        p.append(text(xs[c] + bw / 2, my + 38, st, size=20, family=NOTEF, style="italic"))
        for r in range(3):
            x, y = xs[c], my + 58 + r * 100
            p.append(f'<rect x="{x}" y="{y}" width="{bw}" height="74" rx="8" fill="{PANEL}" stroke="{DARK}" stroke-width="2"/>')
            p.append(f'<rect x="{x}" y="{y}" width="42" height="74" rx="8" fill="{DARK}"/>')
            p.append(text(x + 21, y + 46, "A", size=24, fill="#ffffff"))
            p.append(text(x + 42 + (bw - 42) / 2, y + 45, "BABS run", size=18))
    # only FreeSurfer 8 -> fMRIPrep is a dependency; MRIQC stands alone
    a0, a1 = xs[1] + bw + 4, xs[2] - 4
    for r in range(3):
        y = my + 58 + r * 100 + 37
        p.append(f'<line x1="{a0}" y1="{y}" x2="{a1-14}" y2="{y}" stroke="{DARK}" stroke-width="4"/>')
        p.append(f'<path d="M{a1},{y} L{a1-16},{y-9} L{a1-16},{y+9} Z" fill="{DARK}"/>')
    p.append(text(mx + mw / 2, my + mh - 14, "fMRIPrep waits on FreeSurfer 8; MRIQC stands alone", size=16, family=NOTEF, style="italic"))
    p += arrow(mx + mw, top + 270, 1125, "")
    # the same studies out, each now holding its derivatives, one column per stage
    sx, sw = 1122, 270
    short = {"FreeSurfer 8": "FS 8"}
    cols = [("raw", sx + 12)] + [(short.get(st, st), sx + 84 + i * 62) for i, st in enumerate(stages)]
    for name, cx_ in cols:
        p.append(text(cx_ + 25, top + 124, name, size=15, family=NOTEF, style="italic"))
    for r, sid in enumerate(studies):
        y = top + 136 + r * 110
        p.append(f'<rect x="{sx}" y="{y}" width="{sw}" height="92" rx="10" fill="#ffffff" stroke="{DARK}" stroke-width="2"/>')
        p.append(text(sx + 12, y + 22, f"study-{sid}", size=15, anchor="start", family=NOTEF))
        p.append(f'<rect x="{sx+76}" y="{y+30}" width="{sw-84}" height="56" rx="8" fill="{CONNECT}"/>')
        for _, cx_ in cols:
            p.append(stack_icon(cx_, y + 42, "", w=50))
    p.append(text(sx + sw / 2, top + 486, "derivatives land in each study", size=19, family=NOTEF, style="italic"))
    # OpenNeuro: where the sources come from and the derivatives go back to
    ox, oy, ow, oh = 590, top + 520, 220, 64
    p.append(f'<rect x="{ox}" y="{oy}" width="{ow}" height="{oh}" rx="8" fill="{DARK}"/>')
    p.append(logo(logo_dir, "on-light-horz.svg", ox + 10, oy + 6, 200, 52))
    p.append(
        f'<path d="M{ox},{oy+oh/2} C{ox-300},{oy+oh/2} 80,{oy+40} 80,{top+505}" '
        f'fill="none" stroke="{DARK}" stroke-width="6"/>'
    )
    p.append(f'<path d="M80,{top+488} L67,{top+510} L93,{top+510} Z" fill="{DARK}"/>')
    p.append(text(330, oy + 20, "source datasets", size=19, family=NOTEF, style="italic"))
    p.append(
        f'<path d="M1260,{top+500} C1260,{oy+oh/2} {ox+ow+300},{oy+oh/2} {ox+ow+20},{oy+oh/2}" '
        f'fill="none" stroke="{DARK}" stroke-width="6" stroke-dasharray="14 9"/>'
    )
    p.append(f'<path d="M{ox+ow+2},{oy+oh/2} L{ox+ow+24},{oy+oh/2-13} L{ox+ow+24},{oy+oh/2+13} Z" fill="{DARK}"/>')
    p.append(text(1070, oy + 20, "derivatives back", size=19, family=NOTEF, style="italic"))
    return p


def main(path, logo_dir):
    p = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
    ]
    p += part_a(logo_dir, 16)
    p.append(f'<line x1="20" y1="480" x2="{W-20}" y2="480" stroke="#cccccc" stroke-width="2"/>')
    p += part_b(logo_dir, 496)
    p.append("</svg>")
    with open(path, "w") as f:
        f.write("\n".join(p) + "\n")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
