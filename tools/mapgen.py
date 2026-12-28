#!/usr/bin/env python3
"""The architecture map, with a request travelling down through the layers.

Motion pattern: one request enters at the top of the bus and moves down it.
Each layer comes alive as the request reaches it, in sequence: a soft accent
band behind the layer, the hairline brightening, the marker lifting. Then the
cycle repeats. CSS keyframes only, because the SVG is loaded through <img>.

Rows are laid out cumulatively rather than on a fixed band, because a long
technology row wraps to more than one line and the ones below it move down.
"""
import os

from build3 import THEMES as C
from minify import minify
from build4 import MAP_DESK, MAP_MOB, ROLE_C
from gen_hero import Typer, sans

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "tools" else HERE
OUT = os.path.join(ROOT, "assets")
CYCLE = 9.0  # seconds for one request to fall through every layer

# label, technologies, role phrase (desktop only)
LAYERS = [
    ("Web applications", "React, Tailwind, HTML, CSS, jQuery, TypeScript",
     "where a request starts"),
    ("Desktop applications", "C# WinForms, ElectronJS",
     "the same code, on the machine"),
    ("API", "FastAPI, Express, PHP", "request in, response out"),
    ("Auth", "JWT, role-scoped endpoints", "who is asking, what they may do"),
    ("Messaging", "Kafka, queues, background workers", "work that outlives the request"),
    ("Intelligence", "PyTorch, TensorFlow, OpenCV, MediaPipe, InsightFace, ONNX Runtime, "
                     "scikit-learn",
     "decisions inside the path"),
    ("Data", "SQL Server, MySQL, SQLite, MongoDB, pandas", "what has to stay true"),
    ("Languages", "C, C++, C#, Python, JavaScript, TypeScript, PHP, SQL, MIPS assembly, "
                  "HTML, CSS, React, Express, FastAPI, WinForms, Unity, Electron",
     "the complete set"),
]


def geom(layout):
    return dict(MAP_DESK if layout == "desktop" else MAP_MOB)


def wrap(text, font, size, max_w):
    """Greedy wrap on comma boundaries, so a row never splits a technology."""
    words = text.split(", ")
    lines, cur = [], ""
    for w in words:
        cand = w if not cur else cur + ", " + w
        if font.width(cand) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur + ",")
            cur = w
    if cur:
        lines.append(cur)
    return lines


def layout_rows(g, layout):
    """Positions for every row, accounting for wrapped technology lines."""
    tech_font = sans(400, 32)
    role_font = sans(400, 32)
    rows = []
    y = g["y0"]
    for name, tech, role in LAYERS:
        if layout == "desktop":
            rw = Typer(role_font, g["role_s"], 0).width(role) if role else 0
            max_w = g["W"] - g["m"] - rw - 26 - g["tech_x"]
        else:
            max_w = g["W"] - g["m"] - g["tech_x"]
        lines = wrap(tech, Typer(tech_font, g["tech_s"], 0), g["tech_s"], max_w)
        h = g["band"] + (len(lines) - 1) * g["line"]
        rows.append(dict(name=name, role=role, lines=lines, y=y, h=h))
        y += h
    return rows, y


def arrival(rows, bus_top, bus_bot):
    span = float(bus_bot - bus_top)
    return [((r["y"] + 4) - bus_top) / span for r in rows]


def map_css(span, animated):
    return """
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes flow{0%%{transform:translateY(0);opacity:0}3%%{opacity:1}
 90%%{opacity:1}97%%{transform:translateY(%dpx);opacity:0}100%%{opacity:0}}
@keyframes flowh{0%%{transform:translateY(0);opacity:0}3%%{opacity:.18}
 90%%{opacity:.18}97%%{transform:translateY(%dpx);opacity:0}100%%{opacity:0}}
@keyframes rowfx{0%%,100%%{opacity:0}3%%{opacity:1}9%%{opacity:1}19%%{opacity:0}}
.rise{animation:rise .85s cubic-bezier(.22,.68,.16,1) both}
.flow{animation:flow %.1fs linear infinite}
.flowh{animation:flowh %.1fs linear infinite}
.rowfx{animation:rowfx %.1fs linear infinite;animation-fill-mode:both}
@media (prefers-reduced-motion: reduce){.rise,.flow,.flowh,.rowfx{animation:none}}
""" % (span, span, CYCLE, CYCLE, CYCLE)


def map_svg(theme, layout, animated):
    c = C[theme]
    g = geom(layout)
    rows, bottom = layout_rows(g, layout)
    bus_top = g["y0"] - 26
    bus_bot = bottom - 26
    W, m = g["W"], g["m"]
    H = bottom + (28 if layout == "desktop" else 22)
    span = bus_bot - bus_top
    delays = arrival(rows, bus_top, bus_bot)
    defs, bands, out = [], [], []

    for i, r in enumerate(rows):
        y = r["y"]
        d = delays[i] * CYCLE
        anim = ' style="animation-delay:%.2fs"' % d if animated else ""
        hair = y - (18 if layout == "desktop" else 16)

        # the row's own light: band, hairline and marker as one group, one animation
        if animated:
            bands.append('<g class="rowfx"%s>'
                         '<rect x="%d" y="%d" width="%d" height="%d" fill="%s" fill-opacity=".085"/>'
                         '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
                         '<rect x="%d" y="%d" width="7" height="7" fill="%s"/>'
                         '</g>'
                         % (anim, g["label_x"] - 10, y - (16 if layout == "desktop" else 15),
                            W - m - g["label_x"] + 12, r["h"] - (14 if layout == "desktop" else 12),
                            c["accent"], g["label_x"] - 10, hair, W - m, hair, c["accent"],
                            g["bus"] - 3, y + 1, c["accent"]))

        # static structure: hairline, connector and the resting marker
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
                   % (g["label_x"], hair, W - m, hair, c["line"]))
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
                   % (g["bus"], y + 4, g["label_x"] - 8, y + 4, c["line"]))
        rest = ' opacity=".4"' if animated else ""
        out.append('<rect x="%d" y="%d" width="7" height="7" fill="%s"%s/>'
                   % (g["bus"] - 3, y + 1, c["accent"], rest))

        # all of the row's type rises together: one animation for the row, not one per letter
        lab = Typer(sans(600, 32), g["lab_s"], 0)
        lk, _ = lab.draw(r["name"], g["label_x"], y + (10 if layout == "desktop" else 8),
                         cls="ltr", stagger=0)
        defs.append(lab.defs_block())

        tt = Typer(sans(400, 32), g["tech_s"], 0)
        tech_y = y + (10 if layout == "desktop" else 30)
        parts = []
        for n, line in enumerate(r["lines"]):
            tk, _ = tt.draw(line, g["tech_x"], tech_y + n * g["line"], cls="ltr", stagger=0)
            parts.append(tk)
        defs.append(tt.defs_block())

        role_g = ""
        if layout == "desktop" and r["role"]:
            rt = Typer(sans(400, 32), g["role_s"], 0)
            rw = rt.width(r["role"])
            rk, _ = rt.draw(r["role"], int(W - m - rw), y + 10, cls="ltr", stagger=0)
            defs.append(rt.defs_block())
            role_g = '<g fill="%s">%s</g>' % (ROLE_C[theme], rk)

        # the row's type rises on load, one animation for the row, staggered row to row
        rise = ' style="animation-delay:%.2fs"' % (i * 0.06) if animated else ""
        out.append('<g class="rise"%s><g fill="%s">%s</g><g fill="%s">%s</g>%s</g>'
                   % (rise, c["muted"], lk, c["text"], "".join(parts), role_g))

    bus = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
           % (g["bus"], bus_top, g["bus"], bus_bot, c["line"])]
    if animated:
        bus.append('<circle r="3" cx="%d" cy="%d" fill="%s" class="flow"/>'
                   % (g["bus"], bus_top, c["accent"]))
        bus.append('<circle r="7" cx="%d" cy="%d" fill="%s" opacity=".16" class="flowh"/>'
                   % (g["bus"], bus_top, c["accent"]))
    else:
        y = rows[3]["y"] + 3
        bus.append('<circle r="3" cx="%d" cy="%d" fill="%s"/>' % (g["bus"], y, c["accent"]))
        bus.append('<circle r="7" cx="%d" cy="%d" fill="%s" opacity=".16"/>'
                   % (g["bus"], y, c["accent"]))

    css = map_css(span, animated) if animated else ""
    aria = ("A request enters at the top and travels down through eight layers, each one coming "
            "alive as it is reached: web applications, desktop applications, API, auth, "
            "messaging, intelligence, data, and the languages underneath them all.")
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="%s">' % (W, H, W, H, aria),
        "<defs>%s</defs>" % "\n".join(defs),
        "<style>%s</style>" % css if css else "",
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        "\n".join(bands + bus + out),
        "</svg>",
        "",
    ])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for theme in ("light", "dark"):
        for layout in ("desktop", "mobile"):
            for anim in (True, False):
                name = "map-%s-%s%s.svg" % (theme, layout, "" if anim else "-static")
                open(os.path.join(OUT, name), "w", encoding="utf-8").write(
                    minify(map_svg(theme, layout, anim)))
                print(name)
