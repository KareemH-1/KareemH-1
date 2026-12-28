#!/usr/bin/env python3
"""Generate the profile README hero as a self-contained animated SVG.

Text is converted to vector outlines so the file renders identically on any
machine (no webfonts, no font-stack guessing). Every animated element's base
attributes describe the finished state, so a renderer that ignores CSS/SMIL
still shows a complete frame.
"""
import io
import os
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

_cache = {}
_hb = {}


def load(path, axes):
    key = (path, tuple(sorted(axes.items())))
    if key in _cache:
        return _cache[key]
    f = TTFont(path)
    f = instantiateVariableFont(f, axes, inplace=True)
    _cache[key] = f
    return f


def hb_font(path, axes):
    key = (path, tuple(sorted(axes.items())))
    if key in _hb:
        return _hb[key]
    f = load(path, axes)
    buf = io.BytesIO()
    f.save(buf)
    face = hb.Face(buf.getvalue())
    hbf = hb.Font(face)
    _hb[key] = hbf
    return hbf


def sans(weight=600, opsz=32):
    return load(os.path.join(FONTS, "Inter.ttf"), {"wght": weight, "opsz": opsz})


def mono(weight=500):
    return load(os.path.join(FONTS, "JetBrainsMono.ttf"), {"wght": weight})


_SEQ = [0]
_hbf = {}


def hb_from(font):
    key = id(font)
    if key not in _hbf:
        buf = io.BytesIO()
        font.save(buf)
        _hbf[key] = hb.Font(hb.Face(buf.getvalue()))
    return _hbf[key]


class Typer:
    """Lays out a string as glyph outlines using HarfBuzz shaping (real kerning)."""

    def __init__(self, font, size, tracking=0.0):
        _SEQ[0] += 1
        self.prefix = "t%d_" % _SEQ[0]
        self.font = font
        self.upem = font["head"].unitsPerEm
        self.scale = size / self.upem
        self.glyphset = font.getGlyphSet()
        self.order = font.getGlyphOrder()
        self.hbfont = hb_from(font)
        self.tracking = tracking
        self.defs = {}

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf)
        out = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self.order[info.codepoint], pos.x_advance, pos.x_offset, pos.y_offset))
        return out

    def path_for(self, gname):
        if gname not in self.defs:
            pen = SVGPathPen(self.glyphset)
            self.glyphset[gname].draw(pen)
            self.defs[gname] = pen.getCommands()
        return self.defs[gname]

    def width(self, text):
        return sum(a for _, a, _, _ in self.shape(text)) * self.scale + self.tracking * len(text)

    def draw(self, text, x, y, cls="ltr", stagger=0.0, delay=0.0):
        out = []
        cx = x
        i = 0
        for gname, adv, xoff, yoff in self.shape(text):
            self.path_for(gname)
            if self.defs.get(gname):
                style = ""
                if stagger:
                    style = ' style="animation-delay:%.3fs"' % (delay + i * stagger)
                out.append(
                    '<use href="#%s%s" x="%.2f" y="%.2f" class="%s"%s/>'
                    % (self.prefix, gname, cx + xoff * self.scale, y - yoff * self.scale, cls, style)
                )
                i += 1
            cx += adv * self.scale + self.tracking
        return "\n".join(out), cx

    def defs_block(self):
        parts = []
        for gname, d in self.defs.items():
            if not d:
                continue
            parts.append(
                '<path id="%s%s" transform="scale(%.6f -%.6f)" d="%s"/>'
                % (self.prefix, gname, self.scale, self.scale, d)
            )
        return "\n".join(parts)
