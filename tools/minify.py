"""Shrink generated SVG without changing what it draws.

Two things only: drop the indentation and newlines the generators emit, and
round geometry attributes and path data to one decimal. Colours, transform
matrices, CSS timings and percentages are left exactly as generated, because
rounding those would change the art rather than the file size.
"""
import re

_NUM = re.compile(r"-?\d+\.\d{2,}")
_GEOM = re.compile(r'\b(d|x|y|cx|cy|r|x1|y1|x2|y2|width|height|points)="([^"]*)"')


def _round(m):
    s = ("%.1f" % round(float(m.group(0)), 1)).rstrip("0").rstrip(".")
    return "0" if s in ("", "-0", "-") else s


def minify(svg):
    def fix(m):
        return '%s="%s"' % (m.group(1), _NUM.sub(_round, m.group(2)))

    svg = _GEOM.sub(fix, svg)
    svg = re.sub(r">\s+<", "><", svg)
    svg = re.sub(r"\s{2,}", " ", svg)
    svg = svg.replace("\n", "").strip()
    return svg + "\n"
