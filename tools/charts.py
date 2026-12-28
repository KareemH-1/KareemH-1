#!/usr/bin/env python3
"""The data plate: three charts drawn from his own repositories.

commits by month and commits by hour come from git log across every cloned
repo (deduped by commit sha, all branches, his author address). language split
comes from real bytes on disk at HEAD, vendored and generated files excluded.
Everything is drawn in the page's own language: hairline rules, mono labels,
one accent.
"""
import json
import os

from build3 import THEMES as C
from minify import minify
from build4 import ROLE_C
from gen_hero import Typer, sans, mono

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "tools" else HERE
DATA = os.path.join(ROOT, "data")
OUT = os.path.join(ROOT, "assets")

PLATE_D = dict(W=1040, m=44, cap_s=11, note_s=10, lab_s=10, tiny_s=9, val_s=10)
PLATE_M = dict(W=380, m=22, cap_s=9, note_s=8, lab_s=8, tiny_s=7, val_s=8)


def load():
    commits = json.load(open(os.path.join(DATA, "commits.json")))
    langs = json.load(open(os.path.join(DATA, "langs.json")))
    return commits, langs


def comma(n):
    return "{:,}".format(int(n))


def band_caption(out, defs, c, g, x, y, text, note=None, W=None):
    t = Typer(sans(600, 32), g["cap_s"] + 1, 0)
    k, _ = t.draw(text, x, y)
    defs.append(t.defs_block())
    out.append('<g fill="%s">%s</g>' % (c["muted"], k))
    if note:
        note = note.replace("\u00b7  ", "\u00b7 ")
        n = Typer(sans(400, 32), g["note_s"] + 1, 0)
        nk, _ = n.draw(note, 0, y)
        defs.append(n.defs_block())
        w = n.width(note)
        nk, _ = n.draw(note, int(W - g["m"] - w), y)
        out.append('<g fill="%s">%s</g>' % (ROLE_C[theme_of(c)], nk))


def theme_of(c):
    return "dark" if c["bg"].lower() != "#ffffff" else "light"


def plate(theme, layout, animated):
    c = C[theme]
    g = PLATE_D if layout == "desktop" else PLATE_M
    W, m = g["W"], g["m"]
    commits, langs = load()
    out, defs = [], []

    months = commits["commits_by_month"]
    keys = sorted(months)
    vals = [months[k] for k in keys]
    mmax = max(vals) or 1
    hours = [commits["commits_by_hour"][str(h)] for h in range(24)]
    hmax = max(hours) or 1
    lb = langs["language_bytes"]
    lb_total = float(langs["total_bytes"])
    rows = list(lb.items())[:9]
    lmax = max(v for _, v in rows) or 1

    plot_w = W - 2 * m
    # ---------------------------------------------------------------- months
    y = 34
    band_caption(out, defs, c, g, m, y, "Commits by month",
                 (("%s to %s, " % (keys[0][:4], keys[-1][:4]))
                  if layout == "desktop" else "") + comma(sum(vals)) + " commits", W)
    base = y + (118 if layout == "desktop" else 96)
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
               % (m, base, W - m, base, c["line"]))
    pitch = plot_w / float(len(keys))
    bw = pitch * (0.58 if layout == "desktop" else 0.62)
    bh = 96 if layout == "desktop" else 74
    for i, (k, v) in enumerate(zip(keys, vals)):
        h = max(2.0, bh * v / float(mmax))
        x = m + i * pitch + (pitch - bw) / 2.0
        cls = ' class="bar" style="animation-delay:%.3fs"' % (0.014 * i) if animated else ""
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity=".82"%s/>'
                   % (x, base - h, bw, h, c["accent"], cls))
    # month ticks
    every = 3 if layout == "desktop" else 6
    for i, k in enumerate(keys):
        if i % every:
            continue
        t = Typer(sans(400, 32), g["tiny_s"], 0)
        label = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug",
                 "Sep", "Oct", "Nov", "Dec"][int(k[5:]) - 1]
        if k[5:] == "01":
            label = "%s %s" % (label, k[2:4])
        kk, _ = t.draw(label, m + i * pitch + (pitch - t.width(label)) / 2.0, base + 14)
        defs.append(t.defs_block())
        out.append('<g fill="%s" opacity=".85">%s</g>' % (ROLE_C[theme], kk))
    y = base + 46

    # ------------------------------------------------------------- languages
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
               % (m, y - 14, W - m, y - 14, c["line"]))
    band_caption(out, defs, c, g, m, y, "Language, by bytes",
                 "across public repos" if layout == "desktop" else "public repos", W)
    y += 22
    if layout == "desktop":
        name_w, bar_x, bar_w, row_h = 108, m + 118, 300, 20
    else:
        name_w, bar_x, bar_w, row_h = 78, m + 84, 150, 17
    for i, (name, v) in enumerate(rows):
        pct = 100.0 * v / lb_total
        label = name if layout == "desktop" else name[:9]
        t = Typer(sans(500, 32), g["lab_s"], 0)
        tw = t.width(label)
        kk, _ = t.draw(label, int(bar_x - 14 - tw), y + i * row_h)
        defs.append(t.defs_block())
        out.append('<g fill="%s">%s</g>' % (c["text"], kk))
        w = max(1.5, bar_w * v / float(lmax))
        cls = ' class="hbar" style="animation-delay:%.3fs"' % (0.04 * i + 0.2) if animated else ""
        out.append('<rect x="%d" y="%d" width="%.1f" height="%d" fill="%s" opacity=".62"%s/>'
                   % (bar_x, y + i * row_h - (7 if layout == "desktop" else 6), w,
                      8 if layout == "desktop" else 7, c["accent"], cls))
        p = Typer(mono(400), g["val_s"], 0)
        pk, _ = p.draw("%.1f%%" % pct, int(bar_x + bar_w + 12), y + i * row_h)
        defs.append(p.defs_block())
        out.append('<g fill="%s">%s</g>' % (ROLE_C[theme], pk))
    y += len(rows) * row_h + 12

    # ----------------------------------------------------------------- hours
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
               % (m, y - 6, W - m, y - 6, c["line"]))
    y += 6
    band_caption(out, defs, c, g, m, y, "Commits by hour",
                 "Cairo time, peak %02d:00" % hours.index(hmax) if layout == "desktop" else "Cairo", W)
    hb = 74 if layout == "desktop" else 60
    base2 = y + 22 + hb
    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
               % (m, base2, W - m, base2, c["line"]))
    hpitch = plot_w / 24.0
    hw = hpitch * 0.62
    for i, v in enumerate(hours):
        h = max(1.6, hb * v / float(hmax))
        op = ".92" if v == hmax else ".55"
        cls = ' class="bar" style="animation-delay:%.3fs"' % (0.014 * i + 0.08) if animated else ""
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="%s"%s/>'
                   % (m + i * hpitch + (hpitch - hw) / 2.0, base2 - h, hw, h, c["accent"], op, cls))
    for i in (0, 6, 12, 18, 23):
        t = Typer(mono(400), g["tiny_s"], 0)
        lab = "%02d" % i
        kk, _ = t.draw(lab, m + i * hpitch + (hpitch - t.width(lab)) / 2.0, base2 + 14)
        defs.append(t.defs_block())
        out.append('<g fill="%s" opacity=".85">%s</g>' % (ROLE_C[theme], kk))
    H = base2 + 26

    css = ""
    if animated:
        css = """
@keyframes grow{from{transform:scaleY(.02)}to{transform:scaleY(1)}}
@keyframes growx{from{transform:scaleX(.02)}to{transform:scaleX(1)}}
@keyframes fadein{from{opacity:0}to{opacity:1}}
.bar{transform-box:fill-box;transform-origin:bottom;animation:grow .8s cubic-bezier(.22,.68,.16,1) both}
.hbar{transform-box:fill-box;transform-origin:left;animation:growx .65s cubic-bezier(.22,.68,.16,1) both}
@media (prefers-reduced-motion: reduce){.bar,.hbar{animation:none}}
"""
    aria = ("Charts from his repositories: commits per month from %s to %s, %s commits in total; "
            "language split by bytes, largest is %s at %.1f%%; commits by hour of day in Cairo, "
            "peaking at %02d:00." % (keys[0], keys[-1], comma(sum(vals)), rows[0][0],
                                     100.0 * rows[0][1] / lb_total, hours.index(hmax)))
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="%s">' % (W, H, W, H, aria),
        "<defs>%s</defs>" % "\n".join(defs),
        "<style>%s</style>" % css if css else "",
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        "\n".join(out),
        "</svg>",
        "",
    ])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for theme in ("light", "dark"):
        for layout in ("desktop", "mobile"):
            for anim in (True, False):
                name = "data-%s-%s%s.svg" % (theme, layout, "" if anim else "-static")
                open(os.path.join(OUT, name), "w", encoding="utf-8").write(minify(plate(theme, layout, anim)))
                print(name)
