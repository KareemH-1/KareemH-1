#!/usr/bin/env python3
"""Profile page art: an animated hero and an animated stack drawing.

Both are self-contained SVGs (text is outlined, colours baked per theme) so
they render inside a README <img>. Motion is CSS keyframes only, because SMIL
does not run in an SVG loaded through an <img> tag. Base attributes describe
the finished frame, so a renderer with CSS off still shows a complete drawing.
"""
import os
from minify import minify
import re
import build3
from gen_hero import Typer, sans, mono

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "tools" else HERE
OUT = os.path.join(ROOT, "assets")
C = build3.THEMES

PHRASES = ["Backend engineering", "Software engineering", "Data engineering",
           "Web development", "AI/ML Engineering", "Full stack Development"]
SLOT = 2.2  # seconds each title holds the line

# role phrases are the quietest text on the map, but they still have to clear
# body-copy contrast: 7.5:1 light, 7.6:1 dark against their own background.
ROLE_C = {"light": "#4E5664", "dark": "#9CA5AF"}

DESK = dict(W=1040, H=266, m=44, eye_y=58, eye_s=11, name_y=100, name_s=60,
            band_y=134, ph_y=166, ph_s=19, lh=32, rule_y=212, step=52)
MOB = dict(W=380, H=216, m=22, eye_y=40, eye_s=9, name_y=66, name_s=38,
           band_y=86, ph_y=112, ph_s=15, lh=26, rule_y=152, step=40)


def hero_css(g):
    travel = g["W"] - 2 * g["m"]
    cycle = SLOT * len(PHRASES)
    a = 100.0 * 0.25 / cycle
    b = 100.0 * (SLOT - 0.30) / cycle
    c = 100.0 * SLOT / cycle
    return f"""
@keyframes rise{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes run{{0%{{transform:translateX(0);opacity:0}}8%{{opacity:.95}}
 90%{{opacity:.95}}100%{{transform:translateX({travel}px);opacity:0}}}}
@keyframes comet{{0%{{transform:translateX(-40px)}}100%{{transform:translateX({travel + 40}px)}}}}
@keyframes ph{{0%{{opacity:0;transform:translateY(12px)}}
 {a:.2f}%,{b:.2f}%{{opacity:1;transform:translateY(0)}}
 {c:.2f}%,100%{{opacity:0;transform:translateY(-9px)}}}}
.rise{{animation:rise .9s cubic-bezier(.22,.68,.16,1) both}}
.ph{{animation:ph {cycle:.1f}s cubic-bezier(.4,0,.2,1) infinite;animation-fill-mode:both}}
.pkt{{animation:run 9s linear infinite}}
.comet{{animation:comet 9s linear infinite}}
@media (prefers-reduced-motion: reduce){{.rise,.ph,.pkt,.comet{{animation:none}}}}
"""


def hero(theme, layout, animated):
    c = C[theme]
    g = DESK if layout == "desktop" else MOB
    W, H, m = g["W"], g["H"], g["m"]
    out, defs = [], []

    nm = Typer(sans(600, 32), g["name_s"], -1.0 if layout == "desktop" else -0.7)
    nmk, _ = nm.draw("Kareem Ahmed", m, g["name_y"], cls="rise",
                     stagger=0.022 if animated else 0, delay=0.06)
    defs += [nm.defs_block()]

    # the rotating line: one phrase at a time, fade and slide, same baseline
    ph = Typer(sans(500, 32), g["ph_s"], 0)
    rows = []
    for i, p in enumerate(PHRASES if animated else PHRASES[:1]):
        mk, _ = ph.draw(p, m, g["ph_y"])
        if animated:
            rows.append('<g class="ph" style="animation-delay:%.2fs">%s</g>' % (i * SLOT, mk))
        else:
            rows.append("<g>%s</g>" % mk)
    defs.append(ph.defs_block())
    rot = '\n'.join(rows)

    rule = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
            % (m, g["rule_y"], W - m, g["rule_y"], c["line"])]
    # two comets running the rule at different speeds: the flow is the motion
    for i, (cw, dur, delay, op) in enumerate(((150, "9s", "-0.5s", 1.0),
                                              (92, "9s", "-4.8s", .5))):
        gid = "tail%d" % i
        defs.append('<linearGradient id="%s" x1="0" y1="0" x2="1" y2="0">'
                    '<stop offset="0" stop-color="%s" stop-opacity="0"/>'
                    '<stop offset="1" stop-color="%s" stop-opacity="%s"/></linearGradient>'
                    % (gid, c["accent"], c["accent"], op))
        if animated:
            rule.append('<g class="comet" style="animation-duration:%s;animation-delay:%s">'
                        '<rect x="%d" y="%d" width="%d" height="2" fill="url(#%s)"/></g>'
                        % (dur, delay, m, g["rule_y"] - 1, cw, gid))
        else:
            rule.append('<rect x="%d" y="%d" width="%d" height="2" fill="url(#%s)"/>'
                        % (m + int((W - 2 * m) * (0.12 + 0.45 * i)), g["rule_y"] - 1, cw, gid))
    for i, (dur, delay) in enumerate((("9s", "-1.2s"), ("14s", "-5s"), ("18s", "-10s"))):
        if animated:
            rule.append('<circle r="2.6" cy="%d" cx="%d" fill="%s" class="pkt" '
                        'style="animation-duration:%s;animation-delay:%s"/>'
                        % (g["rule_y"], m, c["accent"], dur, delay))
        else:
            rule.append('<circle r="2.6" cy="%d" cx="%d" fill="%s" opacity=".8"/>'
                        % (g["rule_y"], m + int((W - 2 * m) * (0.3 + 0.28 * i)), c["accent"]))

    css = hero_css(g) if animated else ""
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="Kareem Ahmed, computer science student in Cairo. '
        'Backend engineer, software engineer, data engineer, systems engineer.">' % (W, H, W, H),
        '<defs>%s</defs>' % "\n".join(defs),
        "<style>%s</style>" % css if animated else "",
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        '<g fill="%s">%s</g>' % (c["text"], nmk),
        '<g fill="%s">%s</g>' % (ROLE_C[theme], rot),
        "\n".join(rule),
        "</svg>",
        "",
    ])


# ---------------------------------------------------------------- stack drawing
_orig_mono, _orig_sans = build3.mono_label, build3.sans_label
_counter = [0]


def _wrap(orig):
    def f(c, x, y, txt, size, *a, **k):
        mk, d = orig(c, x, y, txt, size, *a, **k)
        _counter[0] += 1
        base = 0.05 * _counter[0]
        seen = [0]

        def rep(_m):
            seen[0] += 1
            return 'class="rise" style="animation-delay:%.3fs"' % (base + seen[0] * 0.006)
        mk = re.sub(r'class="(?:ltr)?"', rep, mk)
        return mk, d
    return f


build3.mono_label = _wrap(_orig_mono)
build3.sans_label = _wrap(_orig_sans)


def stack(theme, layout, animated):
    c = C[theme]
    g = build3.geo_for(layout)
    shift = 200 if layout == "desktop" else 170
    for k in ("y_front", "rail_y", "y_data", "r_data", "y_sys", "r_sys"):
        g[k] -= shift
    for k in ("bal", "ring", "scorer", "q"):
        t = list(g[k]); t[1] -= shift; g[k] = tuple(t)
    g["mach"] = [(x, y - shift, w, h) for (x, y, w, h) in g["mach"]]
    g["H"] = g["r_sys"] + (36 if layout == "desktop" else 28)
    if layout == "desktop":
        g["lab_s"], g["tech_s"], g["mlabel_s"] = 17, 22, 16
        bx, by, bw, bh = g["bal"]
        g["bal"] = (bx, by + 20, bw, bh - 20)
        rx, ry, rr = g["ring"]
        g["ring"] = (rx, ry + 4, rr - 6)
        sx, sy, sw, sh = g["scorer"]
        g["scorer"] = (360, sy, 240, sh)
    W, H, m = g["W"], g["H"], g["m"]

    _counter[0] = 0
    dia, ddefs = build3.diagram(c, g, animated)
    css = build3.css_for(g, animated)

    step = 52 if layout == "desktop" else 40
    grid = ['<g stroke="%s" stroke-width="1" opacity=".26">' % c["line"]]
    x = step
    while x < W:
        grid.append('<line x1="%d" y1="0" x2="%d" y2="%d"/>' % (x, x, H)); x += step
    y = step
    while y < H:
        grid.append('<line x1="0" y1="%d" x2="%d" y2="%d"/>' % (y, W, y)); y += step
    grid.append("</g>")

    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="Stack drawing: a frontend sends requests to a load balancer that '
        'scores them with a PyTorch model and routes them to backend machines, which write to a '
        'data layer over a systems layer.">' % (W, H, W, H),
        "<defs>%s</defs>" % ddefs,
        "<style>%s</style>" % css if animated else "",
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        "\n".join(grid),
        dia,
        "</svg>",
        "",
    ])




# ------------------------------------------------------------ layered map
LAYERS = [
    ("CLIENT", "React, Tailwind", "React, Tailwind",
     "where a request starts"),
    ("API", "FastAPI \u00b7 Express \u00b7 PHP", "FastAPI \u00b7 Express \u00b7 PHP",
     "request in, response out"),
    ("AUTH", "JWT \u00b7 role-scoped endpoints", "JWT \u00b7 role-scoped endpoints",
     "who is asking, what they may do"),
    ("MESSAGING", "Kafka \u00b7 queues \u00b7 background workers", "Kafka \u00b7 workers",
     "work that outlives the request"),
    ("INTELLIGENCE", "PyTorch \u00b7 TensorFlow \u00b7 OpenCV",
     "PyTorch \u00b7 TensorFlow \u00b7 OpenCV", "decisions inside the path"),
    ("DATA", "SQL Server \u00b7 MySQL \u00b7 SQLite \u00b7 MongoDB \u00b7 pandas",
     "SQL Server \u00b7 MySQL \u00b7 MongoDB", "what has to stay true"),
    ("SYSTEMS", "C++ \u00b7 C# \u00b7 MIPS assembly \u00b7 data structures",
     "C++ \u00b7 C# \u00b7 MIPS assembly", "the layer under it all"),
]
MAP_DESK = dict(W=1040, m=44, bus=84, label_x=112, tech_x=252, band=72, y0=64,
                lab_s=13, tech_s=18, role_s=11, line=26, H=604)
MAP_MOB = dict(W=380, m=22, bus=34, label_x=52, tech_x=52, band=84, y0=44,
               lab_s=10, tech_s=14, role_s=11, line=22, H=662)


def map_css(g, animated):
    span = (len(LAYERS) - 1) * g["band"] + 36
    return """
@keyframes rise{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes down{0%%{transform:translateY(0);opacity:0}7%%{opacity:.9}
 93%%{opacity:.9}100%%{transform:translateY(%dpx);opacity:0}}
@keyframes beat{0%%,100%%{opacity:.2}42%%,58%%{opacity:1}}
@keyframes sweep{0%%{transform:translateY(0);opacity:0}8%%{opacity:1}
 88%%{opacity:1}100%%{transform:translateY(%dpx);opacity:0}}
.rise{animation:rise .85s cubic-bezier(.22,.68,.16,1) both}
.bus{animation:down %s linear infinite}
.sweep{animation:sweep 9s cubic-bezier(.4,0,.6,1) infinite}
.mk{animation:beat 4.4s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.rise,.bus,.mk{animation:none}}
""" % (span, span + 60, "%s")


def layered(theme, layout, animated):
    c = C[theme]
    g = MAP_DESK if layout == "desktop" else MAP_MOB
    W, H, m = g["W"], g["H"], g["m"]
    out, defs = [], []
    n = len(LAYERS)
    span = (n - 1) * g["band"] + 36
    bus_top = g["y0"] - 26
    bus_bot = g["y0"] + (n - 1) * g["band"] + 46

    out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
               % (g["bus"], bus_top, g["bus"], bus_bot, c["line"]))
    for i, (dur, delay) in enumerate((("11s", "-1s"), ("17s", "-8s"), ("23s", "-15s"))):
        if animated:
            out.append('<circle r="2.8" cx="%d" cy="%d" fill="%s" class="bus" '
                       'style="animation-duration:%s;animation-delay:%s"/>'
                       % (g["bus"], bus_top, c["accent"], dur, delay))
        else:
            out.append('<circle r="2.8" cx="%d" cy="%d" fill="%s" opacity=".8"/>'
                       % (g["bus"], bus_top + span * (0.25 + 0.3 * i), c["accent"]))

    for i, (name, tech, tech_m, role) in enumerate(LAYERS):
        y = g["y0"] + i * g["band"]
        hair = y - (18 if layout == "desktop" else 16)
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1"/>'
                   % (g["label_x"], hair, W - m, hair, c["line"]))
        xx = g["label_x"]
        while xx < W - m:
            out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1" '
                       'opacity=".35"/>' % (xx, hair, xx, hair + 4, c["muted"]))
            xx += 52 if layout == "desktop" else 40
        out.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.2"/>'
                   % (g["bus"], y + 4, g["label_x"] - 8, y + 4, c["line"]))
        mk = ' class="mk" style="animation-delay:-%.2fs"' % ((n - i) * 0.62) if animated else ""
        out.append('<rect x="%d" y="%d" width="7" height="7" fill="%s"%s/>'
                   % (g["bus"] - 3, y + 1, c["accent"], mk))

        lab = Typer(mono(500), g["lab_s"], 2.0 if layout == "desktop" else 1.6)
        lk, _ = lab.draw(name, g["label_x"], y + (10 if layout == "desktop" else 8),
                         cls="rise", stagger=0.004 if animated else 0,
                         delay=0.05 * i if animated else 0)
        defs.append(lab.defs_block())
        tech_y = y + (10 if layout == "desktop" else 30)
        tt = Typer(sans(400, 32), g["tech_s"], 0)
        tk, _ = tt.draw(tech if layout == "desktop" else tech_m, g["tech_x"], tech_y,
                        cls="rise", stagger=0.004 if animated else 0,
                        delay=0.05 * i + 0.08 if animated else 0)
        defs.append(tt.defs_block())
        out.append('<g fill="%s" opacity=".75">%s</g>' % (c["muted"], lk))
        out.append('<g fill="%s">%s</g>' % (c["text"], tk))
        if layout == "desktop":
            rt = Typer(mono(400), g["role_s"], 1.4)
            rw = rt.width(role)
            rk, _ = rt.draw(role, int(W - m - rw), y + 10, cls="rise",
                            stagger=0.003 if animated else 0,
                            delay=0.05 * i + 0.16 if animated else 0)
            defs.append(rt.defs_block())
            out.append('<g fill="%s">%s</g>' % (ROLE_C[theme], rk))

    if animated:
        out.append('<rect x="%d" y="%d" width="%d" height="34" fill="url(#sw)" class="sweep"/>'
                   % (m, bus_top - 20, W - 2 * m))
    grad = ('<linearGradient id="sw" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0" stop-color="%s" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="%s" stop-opacity=".07"/>'
            '<stop offset="1" stop-color="%s" stop-opacity="0"/></linearGradient>'
            % (c["accent"], c["accent"], c["accent"]))
    css = map_css(g, animated) if animated else ""
    return "\n".join([
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
        'role="img" aria-label="Layered architecture: a client talks to an API layer guarded by '
        'authentication, work that cannot finish inside a request goes to a queue and workers, a '
        'model sits in the request path, and everything reads and writes through a data layer '
        'over a systems layer.">' % (W, H, W, H),
        "<defs>%s%s</defs>" % ("\n".join(defs), grad),
        "<style>%s</style>" % css if animated else "",
        '<rect width="%d" height="%d" fill="%s"/>' % (W, H, c["bg"]),
        "\n".join(out),
        "</svg>",
        "",
    ])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for kind, fn in (("hero", hero),):
        for theme in ("light", "dark"):
            for layout in ("desktop", "mobile"):
                for anim in (True, False):
                    name = "%s-%s-%s%s.svg" % (kind, theme, layout, "" if anim else "-static")
                    open(os.path.join(OUT, name), "w", encoding="utf-8").write(
                        minify(fn(theme, layout, anim)))
                    print(name)
