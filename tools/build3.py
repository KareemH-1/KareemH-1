#!/usr/bin/env python3
"""Profile hero v3: a layered system diagram, animated with CSS only.

The page is one picture: traffic enters at the top left, a balancer scores and
routes it, machines take the load, and the data and systems layers sit beneath
them. Every technology he works with is a label on that drawing, so the drawing
is the skills section. All motion is CSS keyframes with infinite loops and
negative delays; base attributes are the finished state so a renderer without
CSS still shows a complete diagram.
"""
import os
from gen_hero import Typer, sans, mono

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "assets")

THEMES = {
    "light": dict(bg="#FFFFFF", text="#11151B", muted="#5F6875", line="#E3E7EB",
                  faint="#F3F5F7", accent="#B45309", accent_soft="#F59E0B"),
    "dark": dict(bg="#0D1117", text="#E9EEF5", muted="#8B949E", line="#252C35",
                 faint="#151B23", accent="#F5A524", accent_soft="#FFC862"),
}

NAME = "Kareem Ahmed"
EYEBROW = "CAIRO, EGYPT  ·  MSA UNIVERSITY"
TAG = "Backend systems, data pipelines and simulations."

FRONT = "React · TypeScript · Tailwind"
BACK = ["FastAPI", "Express", "PHP"]
MOBILE_BACK = ["FastAPI", "PHP"]
DATA = "pandas · numpy · SQL Server · MySQL · MongoDB"
SYS = "C++ · C# · MIPS assembly · data structures"
ML1, ML2 = "ML SCORER", "PyTorch · OpenCV"


def css_for(geo, animated):
    if not animated:
        return ""
    css = """
@keyframes breathe{0%%,100%%{opacity:.6}50%%{opacity:1}}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes load{0%%{transform:scaleY(.16)}38%%{transform:scaleY(.94)}
 60%%{transform:scaleY(.58)}82%%{transform:scaleY(.32)}100%%{transform:scaleY(.16)}}
@keyframes qflow{0%%,100%%{opacity:.1;transform:scaleY(.4)}
 18%%{opacity:1;transform:scaleY(1)}44%%{opacity:.1;transform:scaleY(.4)}}
@keyframes scan{0%%{transform:translateX(-340px);opacity:0}
 16%%{opacity:1}84%%{opacity:1}100%%{transform:translateX(%dpx);opacity:0}}
@keyframes req{0%%{transform:translateX(0);opacity:0}10%%{opacity:1}
 88%%{opacity:1}100%%{transform:translateX(%dpx);opacity:0}}
@keyframes flow{0%%{transform:translateX(0);opacity:0}12%%{opacity:.85}
 88%%{opacity:.85}100%%{transform:translateX(%dpx);opacity:0}}
@keyframes drop{0%%{transform:translateY(0);opacity:0}18%%{opacity:.75}
 82%%{opacity:.75}100%%{transform:translateY(%dpx);opacity:0}}
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
.req,.bal,.ring,.pkt,.load,.q,.scan,.flow,.drop{will-change:transform,opacity}
.req{animation:req %s linear infinite}
.q{animation:qflow 5.4s linear infinite;transform-box:fill-box;transform-origin:center}
.load{transform-box:fill-box;transform-origin:center bottom}
.pkt{animation-duration:3.1s;animation-timing-function:linear;animation-iteration-count:infinite}
.flow{animation:flow %s linear infinite}
.drop{animation:drop %s linear infinite}
.rise{animation:rise .85s cubic-bezier(.22,.68,.16,1) both}
@media (prefers-reduced-motion: reduce){
 .req,.bal,.ring,.pkt,.load,.q,.scan,.flow,.drop,.rise{animation:none}
}
""" % (geo["scan_to"], geo["req_to"], geo["flow_to"], geo["drop_to"],
       geo["req_dur"], geo["flow_dur"], geo["drop_dur"])
    return css + geo["pk_css"]


def text_block(c, geo, layout):
    m = geo["m"]
    eye_s, name_s, tag_s = geo["eye_s"], geo["name_s"], geo["tag_s"]
    y_eye, y_name, y_tag = geo["y_eye"], geo["y_name"], geo["y_tag"]
    track, stagger = (-1.0, 0.026) if layout == "desktop" else (-0.7, 0.022)

    eye = Typer(mono(500), eye_s, 2.4 if layout == "desktop" else 1.9)
    eye_m, _ = eye.draw(EYEBROW, m, y_eye, cls="rise", delay=0.04)
    nm = Typer(sans(600, 32), name_s, track)
    nm_m, _ = nm.draw(NAME, m, y_name, cls="rise", stagger=stagger, delay=0.1)
    tg = Typer(sans(400, 32), tag_s, 0)
    tg_m, _ = tg.draw(TAG, m, y_tag, cls="rise", delay=0.34)

    defs = "\n".join([eye.defs_block(), nm.defs_block(), tg.defs_block()])
    tick = ('<rect x="%d" y="%d" width="%d" height="2" fill="%s" class="rise"/>'
            % (m, geo["y_tick"], geo["tick_w"], c["accent"]))
    mark = "\n".join([
        tick,
        '<g fill="%s">%s</g>' % (c["muted"], eye_m),
        '<g fill="%s">%s</g>' % (c["text"], nm_m),
        '<g fill="%s">%s</g>' % (c["muted"], tg_m),
        '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
        % (m, geo["y_div"], geo["W"] - m, geo["y_div"], c["line"]),
    ])
    return mark, defs


def mono_label(c, x, y, txt, size, op=".8", cls=""):
    t = Typer(mono(500), size, 1.7)
    mk, _ = t.draw(txt.upper(), x, y, cls=cls)
    return '<g fill="%s" opacity="%s">%s</g>' % (c["muted"], op, mk), t.defs_block()


def sans_label(c, x, y, txt, size, color, op="1"):
    t = Typer(sans(400, 32), size, 0)
    mk, _ = t.draw(txt, x, y)
    return '<g fill="%s" opacity="%s">%s</g>' % (color, op, mk), t.defs_block()


def geo_for(layout):
    if layout == "desktop":
        g = dict(W=1040, H=700, m=44, y_tick=44, tick_w=28, y_div=214,
                 y_eye=70, y_name=134, y_tag=176, eye_s=11, name_s=54, tag_s=16.5,
                 vertical=False,
                 rail_y=300, src_x=44, req_to=296, req_dur="4.4s",
                 bal=(340, 244, 10, 150), ring=(345, 300, 40),
                 scorer=(410, 272, 132, 56), bus_y=0,
                 mach=[(610, 250, 58, 150), (760, 250, 58, 150),
                       (910, 250, 58, 150)],
                 q=(610, 460, 24, 15, 10, 12),
                 y_front=250, y_data=560, r_data=584, y_sys=640, r_sys=664,
                 tech_x=150, lab_s=11, tech_s=14.5, mlabel_s=11,
                 front=FRONT, data=DATA, sys=SYS, mlabels=BACK,
                 scan_to=1380, flow_to=952, flow_dur="9s",
                 drop_to=184, drop_dur="4.8s")
    else:
        g = dict(W=380, H=720, m=22, y_tick=32, tick_w=20, y_div=172,
                 y_eye=56, y_name=110, y_tag=144, eye_s=10, name_s=40, tag_s=14,
                 vertical=True,
                 rail_y=254, src_x=22, req_to=98, req_dur="4.0s",
                 bal=(120, 214, 9, 80), ring=(124, 254, 30),
                 scorer=(22, 306, 336, 52), bus_y=380,
                 mach=[(60, 396, 110, 88), (210, 396, 110, 88)],
                 q=(22, 538, 28, 12, 10, 11),
                 y_front=198, y_data=610, r_data=634, y_sys=668, r_sys=692,
                 tech_x=112, lab_s=10, tech_s=12, mlabel_s=10,
                 front="React · TypeScript · Tailwind",
                 data="SQL Server · MySQL · MongoDB",
                 sys="C++ · C# · MIPS assembly",
                 mlabels=MOBILE_BACK,
                 scan_to=720, flow_to=314, flow_dur="8s",
                 drop_to=148, drop_dur="4.2s")
    bx, by, bw, bh = g["bal"]
    sx, sy, sw, sh = g["scorer"]
    scx = sx + sw + 8
    if g["vertical"]:
        g["pk_css"] = "\n".join(
            "@keyframes pk%d{0%%{transform:translate(0,0);opacity:0}14%%{opacity:1}"
            "86%%{opacity:1}100%%{transform:translate(0,%.1fpx);opacity:0}"
            % (i, my - g["bus_y"]) for i, (mx, my, mw, mh) in enumerate(g["mach"]))
    else:
        scx = sx + sw + 8
        g["pk_css"] = "\n".join(
            "@keyframes pk%d{0%%{transform:translate(0,0);opacity:0}10%%{opacity:1}"
            "90%%{opacity:1}100%%{transform:translate(%.1fpx,0);opacity:0}"
            % (i, mx - scx) for i, (mx, my, mw, mh) in enumerate(g["mach"]))
    return g


def ctext(txt, size, cx, track=1.7):
    return cx - (len(txt) * size * 0.6 + (len(txt) - 1) * track) / 2.0


def diagram(c, g, animated):
    out, defs = [], []
    rail_y, src_x = g["rail_y"], g["src_x"]
    bx, by, bw, bh = g["bal"]
    sx, sy, sw, sh = g["scorer"]
    scx = sx + sw + 8

    # ---- frontend row: where the traffic comes from
    mk, d = mono_label(c, g["m"], g["y_front"], "FRONTEND", g["lab_s"])
    out.append(mk); defs.append(d)
    mk, d = sans_label(c, g["tech_x"], g["y_front"], g["front"], g["tech_s"], c["text"], ".92")
    out.append(mk); defs.append(d)

    # ---- balancer, whatever the flow shape
    out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s"%s/>'
               % (bx, by, bw, bh, c["accent"],
                  ' class="bal" style="animation:breathe 3.6s ease-in-out infinite"' if animated else ""))
    for k in range(5):
        py = by + bh * (k + 0.5) / 5.0
        out.append('<circle cx="%d" cy="%.1f" r="2" fill="%s" opacity=".8"/>'
                   % (bx + bw, py, c["bg"]))
    rx, ry, rr = g["ring"]
    out.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="%s" stroke-width="1.2" '
               'stroke-dasharray="2 10" opacity=".6" class="ring"%s/>'
               % (rx, ry, rr, c["accent"],
                  ' style="transform-origin:%dpx %dpx;animation:spin 12s linear infinite"' % (rx, ry)
                  if animated else ""))

    if g["vertical"]:
        # incoming rail runs into the balancer from the left
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (src_x, rail_y, bx, rail_y, c["line"]))
        for i in range(3):
            st = ' class="req" style="animation-delay:-%.2fs"' % (i * 1.3) if animated else ""
            out.append('<circle cx="%d" cy="%d" r="3.6" fill="%s"%s/>' % (src_x, rail_y, c["accent"], st))
        # balancer feeds the scorer stage below it
        cxb = bx + bw / 2.0
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (cxb, by + bh, cxb, sy, c["line"]))
        # scorer stage, full width
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="none" stroke="%s" '
                   'stroke-width="1.3" opacity=".8"/>' % (sx, sy, sw, sh, c["muted"]))
        mk, d = mono_label(c, sx + 16, sy + sh / 2.0 + 4, ML1, g["lab_s"], ".85")
        out.append(mk); defs.append(d)
        mk, d = mono_label(c, sx + sw - 16 - len(ML2) * (g["lab_s"] * 0.6 + 1.7),
                           sy + sh / 2.0 + 4, ML2, g["lab_s"] * 0.95, ".55")
        out.append(mk); defs.append(d)
        # scorer drops to a bus, the bus feeds each machine
        cxs = sx + sw / 2.0
        out.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (cxs, sy + sh, cxs, g["bus_y"], c["line"]))
        out.append('<line x1="%.0f" y1="%d" x2="%.0f" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (g["mach"][0][0] + g["mach"][0][2] / 2.0, g["bus_y"],
                      g["mach"][-1][0] + g["mach"][-1][2] / 2.0, g["bus_y"], c["line"]))
        for i, (mx, my, mw, mh) in enumerate(g["mach"]):
            tx = mx + mw / 2.0
            out.append('<line x1="%.0f" y1="%d" x2="%.0f" y2="%d" stroke="%s" stroke-width="1.4"/>'
                       % (tx, g["bus_y"], tx, my, c["line"]))
            if animated:
                out.append('<circle r="3" fill="%s" cx="%.0f" cy="%d" class="pkt" '
                           'style="animation:pk%d 3.1s linear infinite;animation-delay:-%.2fs"/>'
                           % (c["accent_soft"], tx, g["bus_y"], i, i * 1.1))
            else:
                out.append('<circle r="3" fill="%s" cx="%.0f" cy="%.0f"/>'
                           % (c["accent_soft"], tx, (g["bus_y"] + my) / 2.0))
    else:
        # rail into the balancer
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (src_x, rail_y, bx, rail_y, c["line"]))
        for i in range(4):
            st = ' class="req" style="animation-delay:-%.2fs"' % (i * 1.1) if animated else ""
            out.append('<circle cx="%d" cy="%d" r="4" fill="%s"%s/>' % (src_x, rail_y, c["accent"], st))
        # balancer to the scorer node
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4"/>'
                   % (bx + bw, rail_y, sx, rail_y, c["line"]))
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="none" stroke="%s" '
                   'stroke-width="1.3" opacity=".75"/>' % (sx, sy, sw, sh, c["muted"]))
        mk, d = mono_label(c, sx + 14, sy + sh / 2.0 - 3, ML1, g["lab_s"], ".85")
        out.append(mk); defs.append(d)
        mk, d = mono_label(c, sx + 14, sy + sh / 2.0 + 14, ML2, g["lab_s"] * 0.95, ".55")
        out.append(mk); defs.append(d)
        # a bus runs behind the machines; each one sits on it
        for i, (mx, my, mw, mh) in enumerate(g["mach"]):
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4" '
                       'opacity=".9"/>' % (sx + sw, rail_y, mx, rail_y, c["line"]))
            if animated:
                out.append('<circle r="3.2" fill="%s" cx="%d" cy="%d" class="pkt" '
                           'style="animation:pk%d 3.1s linear infinite;animation-delay:-%.2fs"/>'
                           % (c["accent_soft"], scx, rail_y, i, i * 0.78))
            else:
                out.append('<circle r="3.2" fill="%s" cx="%.0f" cy="%d"/>'
                           % (c["accent_soft"], scx + (mx - scx) * 0.55, rail_y))

    # ---- machines, load fills, tech labels, drops into the data layer
    durs = [5.4, 7.1, 4.8, 7.8]
    for i, (mx, my, mw, mh) in enumerate(g["mach"]):
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="4" fill="%s" stroke="%s" '
                   'stroke-width="1.3"/>' % (mx, my, mw, mh, c["bg"], c["muted"]))
        st = (' class="load" style="animation:load %.1fs ease-in-out infinite;'
              'animation-delay:-%.2fs"' % (durs[i % 4], i * 1.4)) if animated else ""
        if animated:
            fy, fh = my + 5, mh - 10
        else:
            fh = (mh - 10) * (0.82, 0.58, 0.44, 0.3)[i % 4]
            fy = my + 5 + (mh - 10) - fh
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="3" fill="%s" opacity=".42"%s/>'
                   % (mx + 5, fy, mw - 10, fh, c["accent"], st))
        for k in range(1, 4):
            ty = my + mh * k / 4.0
            out.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1.2" '
                       'opacity=".85"/>' % (mx + mw - 12, ty, mx + mw - 5, ty, c["line"]))
        out.append('<line x1="%.0f" y1="%d" x2="%.0f" y2="%d" stroke="%s" stroke-width="1" '
                   'stroke-dasharray="2 6" opacity=".38"/>'
                   % (mx + mw / 2.0, my + mh, mx + mw / 2.0, g["r_data"], c["muted"]))
        if animated:
            out.append('<circle r="2.3" fill="%s" cx="%.0f" cy="%d" class="drop" '
                       'style="animation:drop %s linear infinite;animation-delay:-%.2fs"/>'
                       % (c["accent"], mx + mw / 2.0, my + mh, g["drop_dur"], i * 1.2))
        else:
            out.append('<circle r="2.3" fill="%s" cx="%.0f" cy="%.0f" opacity=".7"/>'
                       % (c["accent"], mx + mw / 2.0, my + mh + g["drop_to"] * 0.55))
        mk, d = mono_label(c, ctext(g["mlabels"][i].upper(), g["mlabel_s"], mx + mw / 2.0),
                           my + mh + 26, g["mlabels"][i], g["mlabel_s"], ".75")
        out.append(mk); defs.append(d)

    # ---- queue: builds and drains in a wave
    qx, qy, qp, qn, qw, qh = g["q"]
    for i in range(qn):
        st = (' class="q" style="animation-delay:-%.2fs"' % (i * 0.19)) if animated else ""
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="1.5" fill="%s" opacity=".55"%s/>'
                   % (qx + i * qp, qy, qw, qh, c["accent"], st))
    mk, d = mono_label(c, qx, qy + qh + 22, "queue", g["lab_s"] * 0.95, ".6")
    out.append(mk); defs.append(d)

    # ---- data + systems layers
    for name, txt, ly, ry_, in (("data", g["data"], g["y_data"], g["r_data"]),
                                ("systems", g["sys"], g["y_sys"], g["r_sys"])):
        out.append('<rect x="%d" y="%d" width="4" height="4" fill="%s" opacity=".9"/>'
                   % (g["m"], ly - 8, c["accent"]))
        mk, d = mono_label(c, g["m"] + 14, ly, name, g["lab_s"], ".85")
        out.append(mk); defs.append(d)
        mk, d = sans_label(c, g["tech_x"], ly, txt, g["tech_s"], c["text"], ".95")
        out.append(mk); defs.append(d)
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.4" '
                   'opacity=".9"/>' % (g["m"], ry_, g["W"] - g["m"], ry_, c["muted"]))
        xx = g["m"]
        while xx < g["W"] - g["m"]:
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" '
                       'opacity=".35"/>' % (xx, ry_, xx, ry_ + 5, c["muted"]))
            xx += 52 if g["W"] > 600 else 40
        for k in range(2):
            if animated:
                out.append('<circle r="2.4" fill="%s" cx="%d" cy="%d" class="flow" '
                           'style="animation-delay:-%.2fs"/>'
                           % (c["accent"], g["m"], ry_, k * g["flow_to"] / 2.0 / 9.0 + k * 4.4))
            else:
                out.append('<circle r="2.4" fill="%s" cx="%.0f" cy="%d" opacity=".7"/>'
                           % (c["accent"], g["m"] + g["flow_to"] * (0.35 + 0.3 * k), ry_))

    if animated:
        out.append('<rect x="0" y="0" width="200" height="100%%" fill="url(#scan)" '
                   'class="scan" style="animation:scan 15s linear infinite"/>')
    return "\n".join(out), "\n".join(defs)

def build(theme_name, layout="desktop", animated=True):
    c = THEMES[theme_name]
    g = geo_for(layout)
    W, H, m = g["W"], g["H"], g["m"]

    title, tdefs = text_block(c, g, layout)
    dia, ddefs = diagram(c, g, animated)
    css = css_for(g, animated)
    style = "<style>%s</style>" % css if animated else ""

    step = 52 if layout == "desktop" else 40
    grid = ['<g stroke="%s" stroke-width="1" opacity=".30">' % c["line"]]
    x = step
    while x < W:
        grid.append('<line x1="%d" y1="0" x2="%d" y2="%d"/>' % (x, x, H))
        x += step
    y = step
    while y < H:
        grid.append('<line x1="0" y1="%d" x2="%d" y2="%d"/>' % (y, W, y))
        y += step
    grid.append("</g>")

    scan = ('<linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">'
            '<stop offset="0" stop-color="%s" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="%s" stop-opacity=".06"/>'
            '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
            % (c["accent"], c["accent"], c["accent"]))

    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="Kareem Ahmed. Requests arrive from a frontend, a load balancer '
        'scores them with a model and routes them to backend machines, which write to a data '
        'layer over a systems layer.">' % (W, H, W, H),
        '<title>Kareem Ahmed \u2014 backend, data, systems</title>',
        '<defs>', tdefs, ddefs, scan, '</defs>',
        style,
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        "\n".join(grid),
        title,
        dia,
        '</svg>',
        '',
    ])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for theme in ("light", "dark"):
        for layout in ("desktop", "mobile"):
            for anim in (True, False):
                name = "hero-%s-%s%s.svg" % (theme, layout, "" if anim else "-static")
                open(os.path.join(OUT, name), "w", encoding="utf-8").write(build(theme, layout, anim))
                print(name)
