"""Bộ vẽ SVG tối giản (chỉ dùng thư viện chuẩn) cho hình minh họa của cheatsheet.

Chữ trong hình hỗ trợ chỉ số dưới/trên bằng cú pháp `x_{k}` và `x^{2}`.
"""

from __future__ import annotations

import html
import math
import re

INK, MUTED, GRID, AXIS = "#191919", "#666666", "#e6e6e6", "#b5b5b5"
BLUE, ORANGE, AQUA, YELLOW, RED = "#257de0", "#f47230", "#00b894", "#f2a600", "#ec4647"
BLUE_L, ORANGE_L, AQUA_L, GRAY_L = "#cce3fd", "#fde0d1", "#ccf1ea", "#f2f3f5"
MINUS = "−"


def linspace(a: float, b: float, n: int = 200) -> list[float]:
    return [a + (b - a) * i / (n - 1) for i in range(n)]


def logspace(a: float, b: float, n: int = 200) -> list[float]:
    return [10 ** v for v in linspace(a, b, n)]


def fmt(v: float) -> str:
    return f"{v:g}".replace("-", MINUS)


def rich(text: str) -> str:
    out, shift = [], 0.0
    for part in re.split(r"([_^]\{[^}]*\})", text):
        if not part:
            continue
        if part[0] in "_^" and part[1:2] == "{":
            target = 0.28 if part[0] == "_" else -0.42
            size = 0.74
            body = part[2:-1]
            # dy tính theo em của chính tspan (đã thu nhỏ).
            out.append(f'<tspan font-size="{size}em" dy="{(target - shift) / size:.3f}em">{html.escape(body)}</tspan>')
            shift = target
        else:
            dy = f' dy="{-shift:.3f}em"' if shift else ""
            out.append(f"<tspan{dy}>{html.escape(part)}</tspan>")
            shift = 0.0
    return "".join(out)


class Fig:
    def __init__(self, w: int, h: int, title: str):
        self.w, self.h, self.title, self.body, self.n = w, h, title, [], 0

    def add(self, s: str) -> None:
        self.body.append(s)

    def text(self, x, y, s, size=13, c=INK, anchor="start", bold=False, rotate=0, halo=True):
        extra = f' transform="rotate({rotate} {x:.1f} {y:.1f})"' if rotate else ""
        extra += ' font-weight="600"' if bold else ""
        if halo:
            extra += ' stroke="#fff" stroke-width="3" paint-order="stroke" stroke-linejoin="round"'
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" text-anchor="{anchor}"{extra}>{rich(s)}</text>')

    def path(self, pts, c=INK, w=2.0, dash="", fill="none", close=False, opacity=1.0, clip=""):
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        extra += f' fill-opacity="{opacity}"' if opacity != 1 else ""
        extra += f' clip-path="url(#{clip})"' if clip else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"{extra}/>')

    def arrow(self, x1, y1, x2, y2, c=INK, w=1.8, dash="", head=8.0):
        a = math.atan2(y2 - y1, x2 - x1)
        bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
        self.path([(x1, y1), (bx, by)], c, w, dash)
        s = head * 0.45
        self.path([(x2, y2), (bx - s * math.sin(a), by + s * math.cos(a)),
                   (bx + s * math.sin(a), by - s * math.cos(a))], c, 0.5, fill=c, close=True)

    def circle(self, x, y, r, fill="none", c=INK, w=1.5):
        self.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{fill}" stroke="{c}" stroke-width="{w}"/>')

    def rect(self, x, y, w, h, fill="none", c="none", sw=1.2, r=0):
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')

    def box(self, x, y, w, h, label, fill=BLUE_L, c=BLUE, size=13):
        """Khối có nhãn, tâm tại (x, y); dùng | để xuống dòng."""
        self.rect(x - w / 2, y - h / 2, w, h, fill, c, 1.4, 6)
        lines = label.split("|")
        for i, line in enumerate(lines):
            self.text(x, y + (i - (len(lines) - 1) / 2) * (size + 4) + size * 0.35, line, size,
                      anchor="middle", halo=False)

    def legend(self, x, y, items, gap=18):
        for i, (c, label) in enumerate(items):
            self.path([(x, y + i * gap - 4), (x + 18, y + i * gap - 4)], c, 2.6)
            self.text(x + 25, y + i * gap, label, 12)

    def axes(self, *args, **kw) -> "Axes":
        return Axes(self, *args, **kw)

    def svg(self) -> str:
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" '
                f'font-family="\'Segoe UI\', system-ui, Arial, sans-serif" role="img">\n<title>{html.escape(self.title)}</title>\n'
                f'<rect width="{self.w}" height="{self.h}" fill="#fff"/>\n' + "\n".join(self.body) + "\n</svg>\n")


class Axes:
    def __init__(self, fig: Fig, x, y, w, h, xlim, ylim, title="", xlabel="", ylabel="",
                 xticks=(), yticks=(), logx=False, grid=True, frame=True, xfmt=fmt, yfmt=fmt):
        self.f, self.x, self.y, self.w, self.h = fig, x, y, w, h
        self.xlim, self.ylim, self.logx = xlim, ylim, logx
        fig.n += 1
        self.clip = f"c{fig.n}"
        fig.add(f'<clipPath id="{self.clip}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>')
        for t in xticks:
            px = self.px(t)
            if grid:
                fig.path([(px, y), (px, y + h)], GRID, 1)
            fig.text(px, y + h + 16, xfmt(t), 11, MUTED, "middle")
        for t in yticks:
            py = self.py(t)
            if grid:
                fig.path([(x, py), (x + w, py)], GRID, 1)
            fig.text(x - 6, py + 4, yfmt(t), 11, MUTED, "end")
        if frame:
            fig.path([(x, y), (x, y + h), (x + w, y + h)], AXIS, 1)
        if title:
            fig.text(x + w / 2, y - 10, title, 13, anchor="middle", bold=True)
        if xlabel:
            fig.text(x + w / 2, y + h + (34 if xticks else 18), xlabel, 12, MUTED, "middle")
        if ylabel:
            fig.text(max(x - (38 if yticks else 10), 12), y + h / 2, ylabel, 12, MUTED, "middle", rotate=-90)

    def px(self, v):
        a, b = self.xlim
        if self.logx:
            a, b, v = math.log10(a), math.log10(b), math.log10(v)
        return self.x + (v - a) / (b - a) * self.w

    def py(self, v):
        a, b = self.ylim
        return self.y + self.h - (v - a) / (b - a) * self.h

    def p(self, x, y):
        return self.px(x), self.py(y)

    def line(self, xs, ys, c=BLUE, w=2.2, dash="", fill="none", close=False, opacity=1.0):
        self.f.path([self.p(a, b) for a, b in zip(xs, ys)], c, w, dash, fill, close, opacity, self.clip)

    def fn(self, g, c=BLUE, n=240, w=2.2, dash="", lo=None, hi=None):
        lo, hi = self.xlim[0] if lo is None else lo, self.xlim[1] if hi is None else hi
        xs = logspace(math.log10(lo), math.log10(hi), n) if self.logx else linspace(lo, hi, n)
        self.line(xs, [g(v) for v in xs], c, w, dash)

    def area(self, g, lo, hi, fill=BLUE_L, n=120, opacity=0.8):
        xs = linspace(lo, hi, n)
        self.line(xs + [hi, lo], [g(v) for v in xs] + [0, 0], "none", 0, fill=fill, close=True, opacity=opacity)

    def dots(self, xs, ys, c=BLUE, r=4.0):
        for a, b in zip(xs, ys):
            self.f.circle(*self.p(a, b), r, c, "#fff", 1.2)

    def stems(self, xs, ys, c=BLUE, r=3.5):
        for a, b in zip(xs, ys):
            self.f.path([self.p(a, 0), self.p(a, b)], c, 1.5)
        self.dots(xs, ys, c, r)

    def bars(self, xs, ys, width, c=BLUE, fill=None):
        for a, b in zip(xs, ys):
            x0, x1, y0, y1 = self.px(a - width / 2), self.px(a + width / 2), self.py(0), self.py(b)
            self.f.rect(x0, min(y0, y1), x1 - x0, abs(y0 - y1), fill or c, c if fill else "none", 1)

    def arrow(self, x1, y1, x2, y2, c=INK, w=2.0, dash="", head=9.0):
        self.f.arrow(*self.p(x1, y1), *self.p(x2, y2), c, w, dash, head)

    def text(self, x, y, s, size=12, c=INK, anchor="start", dx=0, dy=0, bold=False):
        px, py = self.p(x, y)
        self.f.text(px + dx, py + dy, s, size, c, anchor, bold)

    def hline(self, y, c=MUTED, dash="5 4", w=1.3):
        self.f.path([(self.x, self.py(y)), (self.x + self.w, self.py(y))], c, w, dash)

    def vline(self, x, c=MUTED, dash="5 4", w=1.3):
        self.f.path([(self.px(x), self.y), (self.px(x), self.y + self.h)], c, w, dash)

    def contour(self, g, levels, c=AXIS, n=90, w=1.1):
        """Đường mức bằng marching squares."""
        xs, ys = linspace(*self.xlim, n), linspace(*self.ylim, n)
        z = [[g(a, b) for a in xs] for b in ys]
        d = []
        for lv in levels:
            for j in range(n - 1):
                for i in range(n - 1):
                    corners = [(xs[i], ys[j], z[j][i]), (xs[i + 1], ys[j], z[j][i + 1]),
                               (xs[i + 1], ys[j + 1], z[j + 1][i + 1]), (xs[i], ys[j + 1], z[j + 1][i])]
                    cut = []
                    for k in range(4):
                        (xa, ya, za), (xb, yb, zb) = corners[k], corners[(k + 1) % 4]
                        if (za < lv) != (zb < lv):
                            t = (lv - za) / (zb - za)
                            cut.append(self.p(xa + t * (xb - xa), ya + t * (yb - ya)))
                    for k in range(0, len(cut) - 1, 2):
                        d.append(f"M{cut[k][0]:.1f} {cut[k][1]:.1f}L{cut[k + 1][0]:.1f} {cut[k + 1][1]:.1f}")
        self.f.add(f'<path d="{"".join(d)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
