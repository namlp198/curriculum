"""Sinh hình SVG cho cheatsheets/images/. Mọi đường cong được tính từ công thức, không vẽ tay.

Cách dùng: python tools/cheatsheet_figures.py
"""

from __future__ import annotations

import cmath
import heapq
import math
import random
from pathlib import Path

from svgplot import (AQUA, AQUA_L, AXIS, BLUE, BLUE_L, GRAY_L, GRID, INK, MUTED, ORANGE, ORANGE_L, RED,
                     YELLOW, Fig, linspace, logspace)

OUT = Path(__file__).resolve().parent.parent / "cheatsheets" / "images"
FIGURES = []
PI = math.pi


def figure(func):
    FIGURES.append(func)
    return func


def vi(v: float, digits: int | None = None) -> str:
    """Số viết kiểu Việt Nam: dấu phẩy thập phân, dấu trừ thật."""
    s = f"{v:g}" if digits is None else f"{v:.{digits}f}"
    return s.replace(".", ",").replace("-", "−")


def gauss(x, m=0.0, s=1.0):
    return math.exp(-0.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * PI))


def phi(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def db(v):
    return 20 * math.log10(max(abs(v), 1e-12))


def rot(t, x, y):
    return math.cos(t) * x - math.sin(t) * y, math.sin(t) * x + math.cos(t) * y


# ---------------------------------------------------------------- 01 Đại số tuyến tính

@figure
def la_eigen():
    f = Fig(720, 330, "Biến đổi tuyến tính và vector riêng")
    ap = lambda x, y: (2 * x + y, x + 2 * y)
    for k, title in ((0, "Trước: không gian gốc"), (1, "Sau khi nhân A = [2 1; 1 2]")):
        a = f.axes(30 + 350 * k, 40, 310, 270, (-3.67, 3.67), (-3.2, 3.2), title, frame=False)
        m = ap if k else (lambda x, y: (x, y))
        for g in range(-6, 7):
            for s0, s1 in (((g, -6), (g, 6)), ((-6, g), (6, g))):
                p, q = m(*s0), m(*s1)
                a.line([p[0], q[0]], [p[1], q[1]], "#d9dee5", 1)
        pts = [m(math.cos(t), math.sin(t)) for t in linspace(0, 2 * PI, 100)]
        a.line([p[0] for p in pts], [p[1] for p in pts], AXIS, 1.4)
        s = 1 / math.sqrt(2)
        for v, c in (((s, s), BLUE), ((-s, s), ORANGE), ((1, 0), MUTED)):
            a.arrow(0, 0, *m(*v), c, 2.6)
        a.text(*m(s, s), "3v_{1} (λ = 3)" if k else "v_{1}", 13, anchor="end" if k else "start", dx=-10 if k else 6, dy=2)
        a.text(*m(-s, s), "1v_{2} (λ = 1)" if k else "v_{2}", 13, anchor="end", dx=-6, dy=-2)
        a.text(*m(1, 0), "Ax (đổi hướng)" if k else "x", 13, dx=8, dy=14)
    return f


@figure
def la_svd():
    f = Fig(760, 250, "SVD: xoay, co giãn, xoay")
    th1, th2, s1, s2 = math.radians(-50), math.radians(25), 1.6, 0.6
    vt = lambda x, y: rot(th1, x, y)

    def svt(x, y):
        p = vt(x, y)
        return s1 * p[0], s2 * p[1]
    steps = [("Đầu vào x", lambda x, y: (x, y)), ("V^{T}x: xoay", vt),
             ("ΣV^{T}x: co giãn theo trục", svt), ("UΣV^{T}x: xoay", lambda x, y: rot(th2, *svt(x, y)))]
    v1, v2 = rot(-th1, 1, 0), rot(-th1, 0, 1)
    names = (("v_{1}", "v_{2}"), ("e_{1}", "e_{2}"), ("σ_{1}e_{1}", "σ_{2}e_{2}"), ("σ_{1}u_{1}", "σ_{2}u_{2}"))
    for i, (title, m) in enumerate(steps):
        a = f.axes(10 + 187 * i, 45, 175, 175, (-2, 2), (-2, 2), title, frame=False)
        a.hline(0, "#dddddd", "", 1)
        a.vline(0, "#dddddd", "", 1)
        pts = [m(math.cos(t), math.sin(t)) for t in linspace(0, 2 * PI, 120)]
        a.line([p[0] for p in pts], [p[1] for p in pts], AXIS, 1.6, fill=GRAY_L)
        for v, n, c in ((v1, names[i][0], BLUE), (v2, names[i][1], ORANGE)):
            x, y = m(*v)
            r = math.hypot(x, y)
            a.arrow(0, 0, x, y, c, 2.4)
            a.text(x + 0.27 * x / r, y + 0.27 * y / r, n, 12, anchor="middle", dy=4)
    return f


@figure
def la_projection():
    f = Fig(620, 290, "Bình phương tối thiểu là phép chiếu vuông góc")
    f.path([(60, 235), (400, 235), (540, 150), (200, 150)], BLUE, 1.2, fill=BLUE_L, close=True)
    f.text(90, 226, "C(A): không gian cột", 13, halo=False)
    o, p, b = (170, 195), (400, 180), (400, 50)
    f.arrow(*o, *p, BLUE, 2.6)
    f.arrow(*o, *b, INK, 2.6)
    f.arrow(*p, *b, ORANGE, 2.6)
    f.path([(388, 181), (388, 169), (400, 168)], MUTED, 1.2)
    f.text(255, 108, "b", 15, bold=True)
    f.text(290, 210, "p = Ax̂", 14, bold=True, halo=False)
    f.text(412, 112, "e = b − Ax̂", 14, bold=True)
    f.text(412, 132, "A^{T}e = 0 (vuông góc với mọi cột)", 12, MUTED)
    return f


# ---------------------------------------------------------------- 02 Giải tích

@figure
def ca_derivative_integral():
    f = Fig(720, 300, "Đạo hàm là độ dốc tiếp tuyến, tích phân là diện tích")
    g = lambda x: 0.25 * x * x + 0.5
    a = f.axes(50, 40, 280, 210, (0, 4), (0, 5), "Đạo hàm: độ dốc tiếp tuyến", "x", "f(x)", range(5), range(6))
    a.fn(g)
    slope = (g(3.2) - g(1)) / 2.2
    a.line([0.5, 4], [g(1) - 0.5 * slope, g(1) + 3 * slope], ORANGE, 1.8, "5 4")
    a.line([0.4, 4], [g(1) - 0.3, g(1) + 1.5], AQUA, 2.2)
    a.dots([1, 3.2], [g(1), g(3.2)], INK)
    a.text(2.2, 2.7, "cát tuyến: Δf/Δx", anchor="end")
    a.text(1.7, 0.45, "tiếp tuyến: f′(1) = 0,5")
    a = f.axes(420, 40, 280, 210, (0, 4), (0, 5), "Tích phân: giới hạn của tổng Riemann", "x", "f(x)", range(5), range(6))
    n = 8
    mid = [(i + .5) * 4 / n for i in range(n)]
    a.bars(mid, [g(x) for x in mid], 4 / n - .04, BLUE, BLUE_L)
    a.fn(g)
    a.text(0.2, 4.4, f"∫f dx = {vi(4 ** 3 / 12 + 2, 3)}")
    a.text(0.2, 3.9, f"8 hình chữ nhật: {vi(sum(g(x) * 4 / n for x in mid), 3)}")
    return f


@figure
def ca_taylor():
    f = Fig(680, 300, "Xấp xỉ Taylor của sin x quanh 0")
    a = f.axes(50, 30, 440, 220, (-6.5, 6.5), (-3, 3), "", "x (rad)", "", range(-6, 7, 2), range(-2, 3))
    poly = lambda n: lambda x: sum((-1) ** k * x ** (2 * k + 1) / math.factorial(2 * k + 1) for k in range((n + 1) // 2))
    a.fn(math.sin, INK, w=3)
    for n, c in ((1, BLUE), (3, ORANGE), (7, AQUA)):
        a.fn(poly(n), c)
    f.legend(510, 60, [(INK, "sin x"), (BLUE, "bậc 1: x"), (ORANGE, "bậc 3: x − x³/6"), (AQUA, "bậc 7")], 24)
    f.text(510, 170, "Sai số tại x = 0,5:", 12, MUTED)
    f.text(510, 190, f"bậc 1: {vi(abs(poly(1)(.5) - math.sin(.5)), 4)}", 12)
    f.text(510, 208, f"bậc 3: {vi(abs(poly(3)(.5) - math.sin(.5)), 5)}", 12)
    return f


@figure
def ca_gradient():
    f = Fig(660, 330, "Gradient vuông góc với đường mức")
    a = f.axes(50, 30, 380, 250, (-3.04, 3.04), (-2, 2), "f(x, y) = x²/2 + y²", "x", "y", range(-3, 4), range(-2, 3), grid=False)
    a.contour(lambda x, y: x * x / 2 + y * y, (.25, .75, 1.5, 2.5, 3.75, 5.5), "#84b9f3")
    for x, y in ((-2, 0.8), (1, 1), (1.6, -0.8), (-0.8, -1.1)):
        a.arrow(x, y, x + x * .35, y + 2 * y * .35, ORANGE, 2.4)
        a.dots([x], [y], INK, 3.5)
    a.dots([0], [0], BLUE, 5)
    a.text(0.12, -0.28, "cực tiểu, ∇f = 0")
    f.legend(450, 70, [("#84b9f3", "đường mức f = const"), (ORANGE, "∇f = (x, 2y)")], 24)
    f.text(450, 135, "∇f chỉ hướng tăng nhanh nhất;", 12, MUTED)
    f.text(450, 153, "đi ngược lại là gradient descent.", 12, MUTED)
    return f


# ---------------------------------------------------------------- 03 Xác suất thống kê

@figure
def st_normal():
    f = Fig(680, 270, "Quy tắc 68-95-99,7")
    a = f.axes(40, 30, 600, 185, (-4, 4), (0, 0.43), "", "số độ lệch chuẩn tính từ kỳ vọng", "", range(-4, 5), (),
               xfmt=lambda v: "μ" if v == 0 else f"{'+' if v > 0 else '−'}{abs(v)}σ", grid=False)
    for k, c in ((3, "#e3effd"), (2, "#b6d5f8"), (1, "#84b9f3")):
        a.area(gauss, -k, k, c, opacity=1)
    a.fn(gauss)
    for k, t, h in ((1, "68,27%", .2), (2, "95,45%", .075), (3, "99,73%", .022)):
        a.arrow(0.5, h, k, h, INK, 1.1, head=6)
        a.arrow(-0.5, h, -k, h, INK, 1.1, head=6)
        a.text(0, h, t, 13, anchor="middle", dy=4, bold=True)
    return f


@figure
def st_distributions():
    f = Fig(760, 260, "Ba phân phối hay gặp")
    a = f.axes(40, 40, 200, 165, (-0.7, 10.7), (0, 0.32), "Nhị thức n = 10, p = 0,3", "số lần thành công k", "", range(0, 11, 2), (0, .1, .2, .3), yfmt=vi)
    a.bars(range(11), [math.comb(10, k) * .3 ** k * .7 ** (10 - k) for k in range(11)], .8)
    a = f.axes(295, 40, 200, 165, (-0.7, 12.7), (0, 0.32), "Poisson λ = 3", "số sự kiện k", "", range(0, 13, 2), (0, .1, .2, .3), yfmt=vi)
    a.bars(range(13), [math.exp(-3) * 3 ** k / math.factorial(k) for k in range(13)], .8)
    a = f.axes(550, 40, 200, 165, (0, 5), (0, 1.1), "Mũ λ = 1", "thời gian chờ t", "", range(6), (0, .5, 1), yfmt=vi)
    a.area(lambda t: math.exp(-t), 0, 5)
    a.fn(lambda t: math.exp(-t))
    return f


@figure
def st_bayes():
    f = Fig(680, 280, "Cập nhật Bayes với phân phối chuẩn")
    m1, s1, m2, s2 = 2, 1.2, 4, .8
    s = math.sqrt(1 / (1 / s1 ** 2 + 1 / s2 ** 2))
    m = s * s * (m1 / s1 ** 2 + m2 / s2 ** 2)
    a = f.axes(40, 25, 600, 205, (-2, 8), (0, .72), "", "x", "", range(-2, 9), ())
    for mm, ss, c in ((m1, s1, BLUE), (m2, s2, ORANGE), (m, s, AQUA)):
        a.fn(lambda x: gauss(x, mm, ss), c, w=2.6)
    a.text(.9, gauss(.9, m1, s1), "tiên nghiệm N(2; 1,2²)", anchor="end", dx=-10)
    a.text(4.9, gauss(4.9, m2, s2), "khả năng N(4; 0,8²)", dx=10)
    a.text(m, gauss(m, m, s), f"hậu nghiệm N({vi(m, 2)}; {vi(s, 2)}²)", dx=40, dy=8, bold=True)
    return f


@figure
def st_covariance():
    f = Fig(720, 280, "Hình dạng của hiệp phương sai")
    rnd = random.Random(7)
    for i, r in enumerate((-0.8, 0.0, 0.8)):
        a = f.axes(40 + 235 * i, 35, 200, 180, (-3.6, 3.6), (-3.24, 3.24), f"ρ = {vi(r)}", "x", "y" if i == 0 else "", (-2, 0, 2), (-2, 0, 2))
        xs, ys = [], []
        for _ in range(160):
            u, v = rnd.gauss(0, 1), rnd.gauss(0, 1)
            xs.append(u)
            ys.append(r * u + math.sqrt(1 - r * r) * v)
        a.dots(xs, ys, "#84b9f3", 2.6)
        k = math.sqrt(5.991)
        pts = [(k * math.cos(t), k * (r * math.cos(t) + math.sqrt(1 - r * r) * math.sin(t))) for t in linspace(0, 2 * PI, 100)]
        a.line([p[0] for p in pts], [p[1] for p in pts], ORANGE, 2.2)
    f.text(360, 273, "Điểm: 160 mẫu mô phỏng. Đường cam: elip 95% (χ² hai bậc tự do = 5,991).", 11, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 04 Tối ưu và phương pháp số

@figure
def op_descent():
    f = Fig(720, 300, "Gradient descent, momentum và Newton")
    k = 10.0
    a = f.axes(50, 30, 440, 215, (-10.5, 2.5), (-3.2, 3.2), "f(x, y) = ½(x² + 10y²), số điều kiện κ = 10", "x", "y", range(-10, 3, 2), (-2, 0, 2), grid=False)
    a.contour(lambda x, y: .5 * (x * x + k * y * y), (.5, 3, 9, 20, 36, 56), "#c9ced6")

    def run(lr, beta, n):
        x, y, vx, vy, p = -9.5, 2.4, 0.0, 0.0, [(-9.5, 2.4)]
        for _ in range(n):
            vx, vy = beta * vx - lr * x, beta * vy - lr * k * y
            x, y = x + vx, y + vy
            p.append((x, y))
        return p
    for p, c in ((run(.18, 0, 25), BLUE), (run(.06, .6, 25), ORANGE), ([(-9.5, 2.4), (0, 0)], AQUA)):
        a.line([q[0] for q in p], [q[1] for q in p], c, 1.8)
        a.dots([q[0] for q in p], [q[1] for q in p], c, 3.2)
    f.legend(510, 70, [(BLUE, "GD, η = 0,18"), (ORANGE, "Momentum, η = 0,06; β = 0,6"), (AQUA, "Newton: 1 bước")], 26)
    f.text(510, 160, "GD dao động theo hướng dốc", 12, MUTED)
    f.text(510, 178, "và chậm theo hướng thoải.", 12, MUTED)
    return f


@figure
def op_robust():
    f = Fig(720, 300, "Hàm mất mát bền vững và trọng số IRLS")
    d, cc = 1.345, 2.385
    rho = [(lambda r: r * r / 2, BLUE), (lambda r: r * r / 2 if abs(r) <= d else d * (abs(r) - d / 2), ORANGE),
           (lambda r: cc * cc / 2 * math.log(1 + (r / cc) ** 2), AQUA)]
    wt = [(lambda r: 1, BLUE), (lambda r: 1 if abs(r) <= d else d / abs(r), ORANGE), (lambda r: 1 / (1 + (r / cc) ** 2), AQUA)]
    a = f.axes(50, 40, 280, 190, (-6, 6), (0, 10), "Mất mát ρ(r)", "phần dư chuẩn hóa r", "", range(-6, 7, 2), range(0, 11, 2))
    for g, c in rho:
        a.fn(g, c)
    a = f.axes(380, 40, 280, 190, (-6, 6), (0, 1.15), "Trọng số w(r) = ρ′(r)/r", "phần dư chuẩn hóa r", "", range(-6, 7, 2), (0, .5, 1), yfmt=vi)
    for g, c in wt:
        a.fn(g, c)
    for x, c, t in ((180, BLUE, "bình phương"), (320, ORANGE, "Huber δ = 1,345"), (480, AQUA, "Cauchy c = 2,385")):
        f.path([(x, 284), (x + 18, 284)], c, 2.6)
        f.text(x + 25, 288, t, 12)
    return f


@figure
def op_stepsize():
    f = Fig(760, 260, "Ảnh hưởng của tốc độ học")
    for i, (lr, t) in enumerate(((.1, "η = 0,1: chậm"), (1.8, "η = 1,8: dao động, vẫn hội tụ"), (2.1, "η = 2,1: phân kỳ"))):
        a = f.axes(35 + 245 * i, 40, 210, 165, (-3.4, 3.4), (0, 5.5), t, "x", "f = x²/2" if i == 0 else "", (-2, 0, 2), ())
        a.fn(lambda x: x * x / 2, AXIS, w=2)
        x, p = (-2.8 if lr < 2 else -1.2), []
        for _ in range(10):
            p.append(x)
            x -= lr * x
        c = BLUE if lr < 2 else RED
        a.line(p, [v * v / 2 for v in p], c, 1.4)
        a.dots(p, [v * v / 2 for v in p], c, 3.6)
    f.text(380, 254, "Với f = Lx²/2, gradient descent hội tụ khi 0 < η < 2/L; ở đây L = 1.", 11, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 05 Mạch và tín hiệu tương tự

def resistor(f, x1, y1, x2, y2, label, lx, ly):
    """Điện trở kiểu IEC (hình chữ nhật), nằm ngang hoặc đứng."""
    f.path([(x1, y1), (x2, y2)], INK, 1.6)
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    w, h = (44, 14) if y1 == y2 else (14, 44)
    f.rect(cx - w / 2, cy - h / 2, w, h, "#fff", INK, 1.6)
    f.text(cx + lx, cy + ly, label, 13, anchor="middle")


def ground(f, x, y):
    for i, w in enumerate((10, 6, 2)):
        f.path([(x - w, y + 4 * i), (x + w, y + 4 * i)], INK, 1.6)


def opamp(f, x, y, plus_top=False):
    """Đầu ra tại (x + 60, y); hai đầu vào tại (x, y ± 18)."""
    f.path([(x, y - 36), (x, y + 36), (x + 60, y)], BLUE, 1.8, fill=BLUE_L, close=True)
    top, bottom = ("+", "−") if plus_top else ("−", "+")
    f.text(x + 11, y - 13, top, 15, anchor="middle", halo=False)
    f.text(x + 11, y + 23, bottom, 15, anchor="middle", halo=False)


@figure
def an_opamp():
    f = Fig(760, 250, "Ba mạch khuếch đại thuật toán cơ bản")
    f.text(125, 24, "Đảo: A_{v} = −R_{f}/R_{in}", 13, anchor="middle", bold=True)
    opamp(f, 130, 130)
    f.text(8, 104, "V_{in}", 13)
    resistor(f, 14, 112, 130, 112, "R_{in}", -6, 24)
    f.path([(110, 112), (110, 60), (212, 60), (212, 130)], INK, 1.6)
    resistor(f, 120, 60, 200, 60, "R_{f}", 0, -12)
    f.circle(110, 112, 2.6, INK)
    f.path([(130, 148), (112, 148), (112, 180)], INK, 1.6)
    ground(f, 112, 180)
    f.path([(190, 130), (240, 130)], INK, 1.6)
    f.circle(212, 130, 2.6, INK)
    f.text(220, 122, "V_{out}", 13)

    ox = 265
    f.text(ox + 115, 24, "Không đảo: A_{v} = 1 + R_{f}/R_{g}", 13, anchor="middle", bold=True)
    opamp(f, ox + 90, 90, True)
    f.path([(ox + 30, 72), (ox + 90, 72)], INK, 1.6)
    f.text(ox + 24, 64, "V_{in}", 13)
    f.path([(ox + 150, 90), (ox + 208, 90)], INK, 1.6)
    f.text(ox + 180, 82, "V_{out}", 13)
    f.circle(ox + 170, 90, 2.6, INK)
    f.path([(ox + 170, 90), (ox + 170, 150), (ox + 70, 150), (ox + 70, 108), (ox + 90, 108)], INK, 1.6)
    resistor(f, ox + 80, 150, ox + 160, 150, "R_{f}", 0, 24)
    f.circle(ox + 70, 150, 2.6, INK)
    resistor(f, ox + 70, 150, ox + 70, 215, "R_{g}", -22, 5)
    ground(f, ox + 70, 215)

    ox = 520
    f.text(ox + 115, 24, "Đệm: A_{v} = 1", 13, anchor="middle", bold=True)
    opamp(f, ox + 90, 110, True)
    f.path([(ox + 30, 92), (ox + 90, 92)], INK, 1.6)
    f.text(ox + 24, 84, "V_{in}", 13)
    f.path([(ox + 150, 110), (ox + 208, 110)], INK, 1.6)
    f.text(ox + 180, 102, "V_{out}", 13)
    f.circle(ox + 170, 110, 2.6, INK)
    f.path([(ox + 170, 110), (ox + 170, 170), (ox + 72, 170), (ox + 72, 128), (ox + 90, 128)], INK, 1.6)
    f.text(ox + 115, 200, "Z_{in} rất lớn, Z_{out} rất nhỏ:", 12, MUTED, "middle")
    f.text(ox + 115, 217, "cách ly cảm biến với ADC", 12, MUTED, "middle")
    return f


@figure
def an_rc():
    f = Fig(760, 300, "Mạch RC thông thấp: đáp ứng bước và đáp ứng tần số")
    a = f.axes(45, 40, 195, 200, (0, 5.2), (0, 1.1), "Bước: V_{out}/V_{in}", "t / RC", "", range(6), (0, .25, .5, .75, 1), yfmt=vi)
    a.fn(lambda t: 1 - math.exp(-t))
    a.dots([1, 3, 5], [1 - math.exp(-t) for t in (1, 3, 5)], INK)
    a.text(1, .632, "63,2%", dx=9, dy=8)
    a.text(3, .95, "95,0%", dx=-4, dy=20)
    a.text(5, .993, "99,3%", anchor="end", dy=-9)
    tick = lambda v: {.01: "0,01", .1: "0,1", 1: "1", 10: "10", 100: "100"}[v]
    a = f.axes(300, 40, 190, 200, (.01, 100), (-45, 5), "Biên độ (dB)", "f / f_{c}", "", (.01, .1, 1, 10, 100), (-40, -30, -20, -10, 0), logx=True, xfmt=tick)
    a.fn(lambda w: -10 * math.log10(1 + w * w))
    a.dots([1], [-3.01], INK)
    a.text(1, -3, "−3 dB", dx=8, dy=-2)
    a.text(9, -28, "−20 dB/decade", anchor="end")
    a = f.axes(555, 40, 190, 200, (.01, 100), (-95, 5), "Pha (độ)", "f / f_{c}", "", (.01, .1, 1, 10, 100), (-90, -45, 0), logx=True, xfmt=tick)
    a.fn(lambda w: -math.degrees(math.atan(w)))
    a.dots([1], [-45], INK)
    a.text(1, -45, "−45° tại f_{c}", dx=8, dy=-2)
    return f


@figure
def an_filter2():
    f = Fig(660, 290, "Bộ lọc thông thấp bậc hai theo hệ số phẩm chất Q")
    a = f.axes(55, 25, 400, 215, (.1, 10), (-42, 12), "", "f / f_{0}", "biên độ (dB)", (.1, 1, 10), (-40, -20, 0, 10), logx=True, xfmt=vi)
    items = []
    for q, c, n in ((.5, BLUE, "Q = 0,5 tắt dần tới hạn"), (.5774, ORANGE, "Q = 0,577 Bessel"),
                    (.7071, AQUA, "Q = 0,707 Butterworth"), (2, YELLOW, "Q = 2 có đỉnh cộng hưởng")):
        a.fn(lambda w: -10 * math.log10((1 - w * w) ** 2 + (w / q) ** 2), c)
        items.append((c, n))
    f.legend(472, 60, items, 26)
    f.text(472, 180, "Dốc −40 dB/decade", 12, MUTED)
    f.text(472, 198, "Tại f = f_{0}: |H| = Q", 12, MUTED)
    return f


@figure
def an_chain():
    f = Fig(760, 120, "Chuỗi thu thập tín hiệu")
    blocks = [(65, 100, "Cảm biến|mV, mA"), (205, 110, "Khuếch đại|đặt thang đo"), (350, 110, "Lọc chống|chồng phổ"),
              (490, 90, "ADC|f_{s}, N bit"), (615, 90, "Lọc số,|giảm mẫu"), (718, 64, "Ứng|dụng")]
    for i, (x, w, t) in enumerate(blocks):
        f.box(x, 45, w, 54, t, BLUE_L if i < 3 else ORANGE_L, BLUE if i < 3 else ORANGE, 12)
        if i:
            px, pw, _ = blocks[i - 1]
            f.arrow(px + pw / 2, 45, x - w / 2, 45, MUTED)
    f.text(210, 102, "miền tương tự", 12, MUTED, "middle")
    f.text(605, 102, "miền số", 12, MUTED, "middle")
    f.path([(424, 8), (424, 110)], MUTED, 1.2, "4 4")
    return f


# ---------------------------------------------------------------- 06 Xử lý tín hiệu số

@figure
def ds_aliasing():
    f = Fig(720, 285, "Chồng phổ khi lấy mẫu dưới tần số Nyquist")
    a = f.axes(45, 35, 640, 185, (0, 1), (-1.25, 1.25), "Tín hiệu 9 Hz lấy mẫu ở 10 Hz cho đúng các mẫu của tín hiệu 1 Hz",
               "thời gian (s)", "", (0, .2, .4, .6, .8, 1), (-1, 0, 1), xfmt=vi)
    a.fn(lambda t: math.cos(2 * PI * 9 * t), "#84b9f3", 600, 1.5)
    a.fn(lambda t: math.cos(2 * PI * t), ORANGE, w=2.4)
    n = [i / 10 for i in range(11)]
    a.dots(n, [math.cos(2 * PI * 9 * t) for t in n], INK, 5)
    for x, c, t in ((130, "#84b9f3", "tín hiệu thật 9 Hz"), (310, ORANGE, "tín hiệu giả |9 − 10| = 1 Hz")):
        f.path([(x, 274), (x + 18, 274)], c, 2.6)
        f.text(x + 25, 278, t, 12)
    f.circle(540, 274, 5, INK, "#fff")
    f.text(551, 278, "mẫu", 12)
    return f


@figure
def ds_leakage():
    f = Fig(760, 280, "Rò phổ và cửa sổ")
    n = 64
    hann = [.5 - .5 * math.cos(2 * PI * i / n) for i in range(n)]
    cases = ((10, "10 chu kỳ nguyên, không cửa sổ"), (10.5, "10,5 chu kỳ, không cửa sổ"), (10.5, "10,5 chu kỳ, cửa sổ Hann"))
    for j, (cyc, t) in enumerate(cases):
        w = hann if j == 2 else [1.0] * n
        x = [w[i] * math.sin(2 * PI * cyc * i / n) for i in range(n)]
        mag = [abs(sum(v * cmath.exp(-2j * PI * k * i / n) for i, v in enumerate(x))) * 2 / sum(w) for k in range(n // 2)]
        a = f.axes(50 + 245 * j, 40, 200, 180, (0, 32), (-80, 5), t, "bin k", "dB" if j == 0 else "", (0, 10, 20, 30), (-80, -60, -40, -20, 0))
        for k, v in enumerate(mag):
            v = max(db(v), -80)
            if v > -80:
                f.path([a.p(k, -80), a.p(k, v)], BLUE, 1.8)
                f.circle(*a.p(k, v), 2.6, BLUE, "#fff", .6)
    f.text(380, 274, "DFT 64 điểm của sóng sin biên độ 1. Cửa sổ Hann hạ búp phụ, đổi lại búp chính rộng hơn.", 11, MUTED, "middle")
    return f


def fir_lowpass(n, fc, window):
    m = n - 1
    h = []
    for i in range(n):
        t = i - m / 2
        s = 2 * fc if t == 0 else math.sin(2 * PI * fc * t) / (PI * t)
        h.append(s * window(i, m))
    g = sum(h)
    return [v / g for v in h]


@figure
def ds_filters():
    f = Fig(770, 290, "Đáp ứng tần số của bộ lọc FIR và IIR")
    H = lambda h, w: sum(v * cmath.exp(-1j * w * i) for i, v in enumerate(h))
    xt = (0, .1, .2, .3, .4, .5)
    a = f.axes(50, 40, 300, 190, (0, .5), (-90, 5), "FIR thông thấp 41 tap, f_{c} = 0,1f_{s}", "f / f_{s}", "dB", xt, (-80, -60, -40, -20, 0), xfmt=vi)
    for win, c in ((lambda i, m: 1, BLUE), (lambda i, m: .54 - .46 * math.cos(2 * PI * i / m), ORANGE)):
        h = fir_lowpass(41, .1, win)
        a.fn(lambda x: max(db(H(h, 2 * PI * x)), -89.9), c, 500, 1.8)
    f.legend(220, 58, [(BLUE, "cửa sổ chữ nhật"), (ORANGE, "cửa sổ Hamming")])
    a = f.axes(420, 40, 200, 190, (0, .5), (-60, 5), "So sánh ở f_{c} ≈ 0,1f_{s}", "f / f_{s}", "dB", xt, (-60, -40, -20, 0), xfmt=vi)
    al = 1 - math.exp(-2 * PI * .1)
    K = math.tan(PI * .1)
    nn = 1 / (1 + K * math.sqrt(2) + K * K)
    b, aa = (K * K * nn, 2 * K * K * nn, K * K * nn), (1, 2 * (K * K - 1) * nn, (1 - K * math.sqrt(2) + K * K) * nn)
    for g, c in ((lambda w: H([.25] * 4, w), BLUE), (lambda w: al / (1 - (1 - al) * cmath.exp(-1j * w)), ORANGE), (lambda w: H(b, w) / H(aa, w), AQUA)):
        a.fn(lambda x: max(db(g(2 * PI * x)), -59.9), c, 500, 2)
    f.legend(635, 80, [(BLUE, "TB trượt N = 4"), (ORANGE, "EMA α = 0,467"), (AQUA, "Biquad bậc 2")], 26)
    return f


@figure
def ds_poles():
    f = Fig(720, 310, "Vị trí cực trong mặt phẳng z quyết định đáp ứng xung")
    a = f.axes(30, 40, 240, 230, (-1.4, 1.4), (-1.34, 1.34), "Mặt phẳng z", frame=False)
    pts = [(math.cos(t), math.sin(t)) for t in linspace(0, 2 * PI, 120)]
    a.line([p[0] for p in pts], [p[1] for p in pts], AXIS, 1.6, fill=GRAY_L)
    a.hline(0, "#cccccc", "", 1)
    a.vline(0, "#cccccc", "", 1)
    a.text(1.04, -.16, "1", 11, MUTED)
    a.text(-.5, -.45, "|z| < 1: ổn định", 12, MUTED, "middle")
    th = PI / 5
    for i, (r, c, t) in enumerate(((.6, BLUE, "r = 0,6: tắt nhanh"), (.93, ORANGE, "r = 0,93: tắt chậm, dao động"), (1.08, RED, "r = 1,08: phân kỳ"))):
        for s in (1, -1):
            x, y = a.p(r * math.cos(th), s * r * math.sin(th))
            f.path([(x - 5, y - 5), (x + 5, y + 5)], c, 2.6)
            f.path([(x - 5, y + 5), (x + 5, y - 5)], c, 2.6)
        b = f.axes(320, 40 + 88 * i, 370, 56, (-.5, 30.5), (-17, 17) if r > 1 else (-1.2, 1.7), frame=False)
        f.text(320, 34 + 88 * i, t, 12, bold=True)
        b.hline(0, "#cccccc", "", 1)
        b.stems(range(31), [r ** k * math.sin((k + 1) * th) / math.sin(th) for k in range(31)], c, 2.8)
    f.text(690, 300, "đáp ứng xung h[n], n = 0…30 (ô dưới cùng dùng thang lớn hơn 10 lần)", 11, MUTED, "end")
    return f


# ---------------------------------------------------------------- 07 Điều khiển

@figure
def ct_loop():
    f = Fig(720, 190, "Vòng điều khiển phản hồi")
    y = 70
    for x in (95, 365):
        f.circle(x, y, 15, "#fff", INK, 1.6)
        f.text(x, y + 5, "Σ", 14, anchor="middle", halo=False)
    f.box(235, y, 130, 50, "Bộ điều khiển|C(s)")
    f.box(490, y, 130, 50, "Đối tượng|G(s)", ORANGE_L, ORANGE)
    f.box(340, 155, 130, 40, "Cảm biến H(s)", AQUA_L, AQUA)
    for x1, x2, t in ((20, 80, "r"), (110, 170, "e"), (300, 350, "u"), (380, 425, ""), (555, 700, "y")):
        f.arrow(x1, y, x2, y, INK, 1.6)
        f.text((x1 + x2) / 2 - 4, y - 9, t, 14, anchor="middle")
    f.arrow(365, 15, 365, 55, INK, 1.6)
    f.text(374, 28, "nhiễu tải d", 12, MUTED)
    f.path([(620, y), (620, 155)], INK, 1.6)
    f.circle(620, y, 2.6, INK)
    f.arrow(620, 155, 405, 155, INK, 1.6)
    f.path([(275, 155), (95, 155)], INK, 1.6)
    f.arrow(95, 155, 95, 85, INK, 1.6)
    f.text(104, 103, "−", 16)
    f.text(68, 62, "+", 14)
    f.text(510, 146, "nhiễu đo n cộng vào đây", 12, MUTED, "middle")
    return f


@figure
def ct_damping():
    f = Fig(700, 300, "Đáp ứng bước của hệ bậc hai theo hệ số tắt dần")
    a = f.axes(50, 25, 440, 225, (0, 15), (0, 1.7), "", "ω_{n}t", "y(t)", range(0, 16, 3), (0, .5, 1, 1.5), yfmt=vi)

    def step(z):
        if z < 1:
            d = math.sqrt(1 - z * z)
            return lambda t: 1 - math.exp(-z * t) * (math.cos(d * t) + z / d * math.sin(d * t))
        if z == 1:
            return lambda t: 1 - math.exp(-t) * (1 + t)
        r = math.sqrt(z * z - 1)
        s1, s2 = -z + r, -z - r
        return lambda t: 1 + (s2 * math.exp(s1 * t) - s1 * math.exp(s2 * t)) / (s1 - s2)
    a.hline(1)
    items = []
    for z, c in ((.2, BLUE), (.707, ORANGE), (1, AQUA), (2, YELLOW)):
        a.fn(step(z), c, w=2.4)
        over = math.exp(-PI * z / math.sqrt(1 - z * z)) * 100 if z < 1 else 0
        items.append((c, f"ζ = {vi(z)}: vọt lố {vi(over, 1)}%"))
    f.legend(510, 60, items, 26)
    return f


def simulate_pid(kp, ki, kd, tau=(0.5, 0.2), end=6.0, dt=.002, disturb_at=3.0):
    """Đối tượng 1/((0,5s + 1)(0,2s + 1)); nhiễu tải −0,5 từ t = 3 s; D tính trên đo lường."""
    x1 = x2 = integ = prev = 0.0
    ts, ys = [], []
    for i in range(int(end / dt)):
        t = i * dt
        e = 1 - x2
        integ += ki * e * dt
        u = kp * e + integ - kd * (x2 - prev) / dt
        prev = x2
        x1 += dt * (u - (.5 if t >= disturb_at else 0) - x1) / tau[0]
        x2 += dt * (x1 - x2) / tau[1]
        if i % 12 == 0:
            ts.append(t)
            ys.append(x2)
    return ts, ys


@figure
def ct_pid():
    f = Fig(700, 300, "So sánh P, PI và PID")
    a = f.axes(50, 25, 440, 225, (0, 6), (0, 1.6), "", "thời gian (s)", "y(t)", range(7), (0, .5, 1, 1.5), yfmt=vi)
    a.hline(1)
    a.vline(3, "#cccccc")
    items = []
    for g, c, n in (((4, 0, 0), BLUE, "P: K_{p} = 4"), ((4, 6, 0), ORANGE, "PI: thêm K_{i} = 6"), ((4, 6, .5), AQUA, "PID: thêm K_{d} = 0,5")):
        a.line(*simulate_pid(*g), c, 2.4)
        items.append((c, n))
    a.text(3, .12, "nhiễu tải bắt đầu tác động", 12, MUTED, dx=6)
    f.legend(510, 60, items, 26)
    f.text(510, 150, "P: còn sai số tĩnh 20%", 12, MUTED)
    f.text(510, 168, "I: khử sai số tĩnh", 12, MUTED)
    f.text(510, 186, "D: giảm vọt lố", 12, MUTED)
    return f


@figure
def ct_margins():
    f = Fig(680, 420, "Biên độ dự trữ và pha dự trữ trên đồ thị Bode")
    loop = lambda w: 4 / ((1j * w) * (1 + 1j * w * .5) * (1 + 1j * w * .1))
    ph = lambda w: -90 - math.degrees(math.atan(.5 * w)) - math.degrees(math.atan(.1 * w))
    ws = logspace(-1, 2, 6000)
    wc = min(ws, key=lambda w: abs(abs(loop(w)) - 1))
    wp = min(ws, key=lambda w: abs(ph(w) + 180))
    gm, pm = -db(abs(loop(wp))), 180 + ph(wc)
    a = f.axes(60, 30, 400, 150, (.1, 100), (-80, 40), "", "", "|L| (dB)", (.1, 1, 10, 100), (-80, -40, 0, 40), logx=True, xfmt=vi)
    b = f.axes(60, 220, 400, 150, (.1, 100), (-270, -80), "", "ω (rad/s)", "∠L (độ)", (.1, 1, 10, 100), (-270, -180, -90), logx=True, xfmt=vi)
    a.hline(0)
    b.hline(-180)
    for ax in (a, b):
        ax.vline(wc, ORANGE)
        ax.vline(wp, AQUA)
    a.fn(lambda w: db(abs(loop(w))))
    b.fn(ph)
    a.arrow(wp, 0, wp, -gm, AQUA, 3, head=6)
    b.arrow(wc, -180, wc, ph(wc), ORANGE, 3, head=6)
    f.text(475, 90, f"Biên độ dự trữ GM = {vi(gm, 1)} dB", 12, bold=True)
    f.text(475, 108, f"đo tại ω_{{pc}} = {vi(wp, 2)} rad/s", 12, MUTED)
    f.text(475, 280, f"Pha dự trữ PM = {vi(pm, 1)}°", 12, bold=True)
    f.text(475, 298, f"đo tại ω_{{gc}} = {vi(wc, 2)} rad/s", 12, MUTED)
    f.text(475, 404, "L(s) = 4 / [s(0,5s + 1)(0,1s + 1)]", 12, MUTED)
    return f


# ---------------------------------------------------------------- 08 Hình học 3D

@figure
def ge_frames():
    f = Fig(660, 300, "Biến đổi tọa độ giữa hai frame")
    O, B, P = (90, 245), (330, 190), (470, 80)

    def frame(o, t, c, n):
        for k, lab in ((0, "x"), (PI / 2, "y")):
            e = (o[0] + 85 * math.cos(t + k), o[1] - 85 * math.sin(t + k))
            f.arrow(*o, *e, c, 2.6)
            f.text(e[0] + 13 * math.cos(t + k), e[1] - 13 * math.sin(t + k) + 4, f"{lab}_{{{n}}}", 13, anchor="middle")
        f.circle(*o, 4, c, c)
    f.arrow(*O, *B, MUTED, 2, "6 4")
    f.arrow(*B, *P, ORANGE, 2.2)
    f.arrow(*O, *P, INK, 2.2)
    frame(O, 0, BLUE, "A")
    frame(B, math.radians(15), AQUA, "B")
    f.circle(*P, 6, INK)
    f.text(482, 76, "P", 15, bold=True)
    f.text(225, 238, "t_{AB}", 14)
    f.text(372, 140, "p_{B}", 14, anchor="end")
    f.text(225, 148, "p_{A}", 14, anchor="end")
    f.text(480, 130, "p_{A} = R_{AB} p_{B} + t_{AB}", 14, bold=True)
    f.text(480, 153, "Chỉ số kề nhau phải khớp.", 12, MUTED)
    return f


@figure
def ge_pinhole():
    f = Fig(700, 270, "Mô hình camera lỗ kim")
    y0 = 150
    f.arrow(50, y0, 670, y0, MUTED, 1.4)
    f.text(672, y0 + 18, "Z (trục quang)", 12, MUTED, "end")
    f.path([(240, 60), (240, 240)], BLUE, 3)
    f.text(240, 52, "mặt phẳng ảnh", 13, anchor="middle")
    f.arrow(560, y0, 560, 40, ORANGE, 2.6)
    f.text(572, 92, "Y", 14)
    f.text(560, 32, "P(X, Y, Z)", 13, anchor="middle")
    f.path([(90, y0), (560, 40)], INK, 1.6, "6 4")
    f.circle(90, y0, 5, INK)
    f.text(90, y0 + 24, "C (tâm quang)", 13, anchor="middle")
    yi = y0 - 110 * 150 / 470
    f.circle(240, yi, 5, BLUE, "#fff")
    f.text(230, yi - 10, "p(u, v)", 13, anchor="end")
    f.circle(240, y0, 3.5, MUTED)
    f.text(250, y0 + 18, "điểm chính (c_{x}, c_{y})", 12, MUTED)
    for x2, y, t in ((240, 205, "f"), (560, 252, "Z")):
        mid = (90 + x2) / 2
        f.arrow(mid, y, 90, y, MUTED, 1.2, head=6)
        f.arrow(mid, y, x2, y, MUTED, 1.2, head=6)
        f.text(mid, y - 6, t, 13, anchor="middle")
    f.text(415, 205, "Tam giác đồng dạng: y/f = Y/Z", 13, bold=True, anchor="middle")
    return f


@figure
def ge_epipolar():
    f = Fig(660, 300, "Hình học epipolar")
    C1, C2, P = (60, 250), (600, 250), (330, 40)
    lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    f.path([C1, C2, P], "none", 0, fill=BLUE_L, close=True, opacity=.55)
    f.path([(120, 90), (225, 125), (225, 290), (120, 262)], MUTED, 1.6, fill="#ffffff", close=True, opacity=.8)
    f.path([(540, 90), (435, 125), (435, 290), (540, 262)], MUTED, 1.6, fill="#ffffff", close=True, opacity=.8)
    for c in (C1, C2):
        f.path([c, P], INK, 1.5, "6 4")
        f.circle(*c, 5, INK)
    f.path([C1, C2], ORANGE, 2)
    f.circle(*P, 6, INK)
    x1, x2, e1, e2 = lerp(C1, P, .46), lerp(C2, P, .46), lerp(C1, C2, .17), lerp(C2, C1, .17)
    for e, x in ((e1, x1), (e2, x2)):
        f.path([e, lerp(e, x, 1.25)], AQUA, 2.8)
    for p, n, dx, dy in ((x1, "x", -14, 0), (x2, "x′", 16, 0), (e1, "e", -2, 20), (e2, "e′", 2, 20)):
        f.circle(*p, 4.5, BLUE, "#fff")
        f.text(p[0] + dx, p[1] + dy, n, 14, anchor="middle", bold=True)
    f.text(330, 25, "P", 14, anchor="middle", bold=True)
    f.text(48, 275, "C", 14, anchor="middle", bold=True)
    f.text(612, 275, "C′", 14, anchor="middle", bold=True)
    f.text(330, 242, "đường cơ sở", 12, MUTED, "middle")
    f.text(330, 180, "mặt phẳng epipolar", 12, MUTED, "middle", halo=False)
    f.text(605, 190, "đường", 12, anchor="middle")
    f.text(605, 206, "epipolar", 12, anchor="middle")
    f.arrow(580, 192, 496, 200, AQUA, 1.4, head=7)
    return f


@figure
def ge_manifold():
    f = Fig(660, 270, "Không gian tiếp tuyến và ánh xạ mũ")
    at = lambda t: (330 + 260 * math.cos(t), 330 - 230 * math.sin(t))
    f.path([at(t) for t in linspace(math.radians(25), math.radians(155), 80)], BLUE, 2.6)
    f.text(60, 260, "đa tạp SO(3)", 13, anchor="start")
    f.path([(110, 100), (580, 100)], ORANGE, 2)
    f.text(112, 88, "không gian tiếp tuyến so(3) ≅ R³ tại R", 13)
    f.circle(330, 100, 6, INK)
    f.text(330, 124, "R", 14, anchor="middle", bold=True)
    f.arrow(330, 100, 490, 100, ORANGE, 3)
    f.text(425, 88, "δ", 15, bold=True, anchor="middle")
    q = at(PI / 2 - .62)
    f.circle(*q, 6, AQUA, "#fff")
    f.text(q[0] - 12, q[1] + 24, "R ⊞ δ = R Exp(δ)", 14, anchor="end", bold=True)
    f.arrow(492, 104, q[0] + 3, q[1] - 8, MUTED, 1.5, "5 4")
    f.text(500, 125, "Exp", 13, MUTED)
    f.text(330, 215, "Cộng trực tiếp R + δ sẽ rời khỏi đa tạp:", 12, MUTED, "middle")
    f.text(330, 233, "tối ưu trong không gian tiếp tuyến rồi đưa về bằng Exp.", 12, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 09 Ước lượng trạng thái

@figure
def es_kf1d():
    f = Fig(700, 280, "Một bước lọc Kalman 1D")
    a = f.axes(40, 25, 620, 205, (-3, 5), (0, .75), "", "x", "", range(-3, 6), ())
    for m, v, c in ((0, 1, AXIS), (1, 1.1, BLUE), (1.4, .5, ORANGE), (1.275, .34375, AQUA)):
        a.fn(lambda x: gauss(x, m, math.sqrt(v)), c, w=2.6)
    a.text(-1.0, gauss(-1), "trước: N(0; 1)", anchor="end", dx=-8)
    a.text(2.9, gauss(2.9, 1, math.sqrt(1.1)), "dự đoán: N(1; 1,1)", dx=12, dy=-4)
    a.text(2.12, gauss(2.12, 1.4, math.sqrt(.5)), "phép đo: z = 1,4; R = 0,5", dx=12)
    a.text(1.55, gauss(1.55, 1.275, math.sqrt(.34375)), "sau hiệu chỉnh: N(1,275; 0,344)", dx=14, bold=True)
    return f


@figure
def es_tracking():
    f = Fig(740, 310, "Lọc Kalman theo dõi vị trí với mô hình vận tốc không đổi")
    rnd = random.Random(5)
    dt, q, r = .2, .3, 1.0
    a = f.axes(50, 25, 660, 215, (0, 10), (-4, 17), "", "thời gian (s)", "vị trí (m)", range(0, 11, 2), range(-4, 17, 4))
    x, v = 0.0, 1.0
    s, P = [0.0, 0.0], [[4.0, 0.0], [0.0, 4.0]]
    T, X, Z, E, S = [], [], [], [], []
    for i in range(50):
        acc = rnd.gauss(0, math.sqrt(q))
        x, v = x + v * dt + .5 * acc * dt * dt, v + acc * dt
        z = x + rnd.gauss(0, r)
        s = [s[0] + dt * s[1], s[1]]
        p00 = P[0][0] + 2 * dt * P[0][1] + dt * dt * P[1][1] + q * dt ** 4 / 4
        p01 = P[0][1] + dt * P[1][1] + q * dt ** 3 / 2
        p11 = P[1][1] + q * dt * dt
        k0, k1 = p00 / (p00 + r * r), p01 / (p00 + r * r)
        nu = z - s[0]
        s = [s[0] + k0 * nu, s[1] + k1 * nu]
        P = [[(1 - k0) * p00, (1 - k0) * p01], [(1 - k0) * p01, p11 - k1 * p01]]
        for lst, value in ((T, (i + 1) * dt), (X, x), (Z, z), (E, s[0]), (S, 2 * math.sqrt(P[0][0]))):
            lst.append(value)
    a.line(T + T[::-1], [e + d for e, d in zip(E, S)] + [e - d for e, d in zip(E[::-1], S[::-1])], "none", 0, fill=AQUA_L, close=True)
    a.dots(T, Z, "#84b9f3", 3.4)
    a.line(T, X, INK, 1.8, "6 4")
    a.line(T, E, AQUA, 2.6)
    rmse = lambda u: math.sqrt(sum((b - c) ** 2 for b, c in zip(u, X)) / len(X))
    for px, c, t in ((50, INK, "giá trị thật"), (160, AQUA, "ước lượng KF, dải ±2σ")):
        f.path([(px, 299), (px + 18, 299)], c, 2.6)
        f.text(px + 25, 303, t, 12)
    f.circle(345, 299, 4, "#84b9f3", "#fff")
    f.text(355, 303, "phép đo (mô phỏng)", 12)
    f.text(710, 303, f"RMSE: đo {vi(rmse(Z), 2)} m, KF {vi(rmse(E), 2)} m", 12, anchor="end", bold=True)
    return f


@figure
def es_factor_graph():
    f = Fig(700, 260, "Factor graph của bài toán SLAM nhỏ")
    xs = [(110, 110), (260, 110), (410, 110), (560, 110)]
    lm = [(185, 215), (485, 215)]
    edges = [(xs[0], xs[1], BLUE), (xs[1], xs[2], BLUE), (xs[2], xs[3], BLUE), (xs[0], lm[0], ORANGE), (xs[1], lm[0], ORANGE),
             (xs[2], lm[1], ORANGE), (xs[3], lm[1], ORANGE)]
    for a, b, c in edges:
        f.path([a, b], MUTED, 1.4)
        f.rect((a[0] + b[0]) / 2 - 6, (a[1] + b[1]) / 2 - 6, 12, 12, c, "#fff")
    f.path([(40, 110), (90, 110)], MUTED, 1.4)
    f.rect(34, 104, 12, 12, INK, "#fff")
    f.text(40, 94, "prior", 12, anchor="middle")
    f.path([(110 + 450 * t, 92 - 4 * 52 * t * (1 - t)) for t in linspace(0, 1, 50)], MUTED, 1.4)
    f.rect(329, 34, 12, 12, AQUA, "#fff")
    f.text(335, 25, "khép vòng (loop closure)", 12, anchor="middle")
    for pts, n, fill, k in ((xs, "x", "#fff", 0), (lm, "l", GRAY_L, 1)):
        for i, p in enumerate(pts):
            f.circle(*p, 20, fill, INK, 1.8)
            f.text(p[0], p[1] + 5, f"{n}_{{{i + k}}}", 14, anchor="middle", halo=False)
    f.text(590, 182, "Factor (ô vuông):", 12, MUTED)
    for i, (c, t) in enumerate(((BLUE, "odometry"), (ORANGE, "quan sát mốc"))):
        f.rect(590, 195 + 22 * i, 12, 12, c)
        f.text(608, 206 + 22 * i, t, 12)
    return f


# ---------------------------------------------------------------- 10 Học máy

def polyfit(xs, ys, deg):
    """Khớp đa thức trên [0, 1] bằng cơ sở Chebyshev và khử Gauss."""
    n = deg + 1
    basis = lambda x: [math.cos(k * math.acos(max(-1, min(1, 2 * x - 1)))) for k in range(n)]
    R = [basis(x) for x in xs]
    M = [[sum(r[i] * r[j] for r in R) for j in range(n)] + [sum(r[i] * y for r, y in zip(R, ys))] for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda k: abs(M[k][i]))
        M[i], M[p] = M[p], M[i]
        for k in range(n):
            if k != i:
                g = M[k][i] / M[i][i]
                M[k] = [a - g * b for a, b in zip(M[k], M[i])]
    w = [M[i][n] / M[i][i] for i in range(n)]
    return lambda x: sum(a * b for a, b in zip(w, basis(x)))


@figure
def ml_fit():
    f = Fig(760, 260, "Khớp thiếu, vừa và quá khớp")
    rnd = random.Random(11)
    truth = lambda x: math.sin(2 * PI * x)
    xs = linspace(.03, .97, 12)
    ys = [truth(x) + rnd.gauss(0, .22) for x in xs]
    for i, (d, t) in enumerate(((1, "Bậc 1: khớp thiếu (bias cao)"), (3, "Bậc 3: vừa đủ"), (10, "Bậc 10: quá khớp (variance cao)"))):
        a = f.axes(30 + 248 * i, 40, 215, 160, (0, 1), (-1.8, 1.8), t)
        a.fn(truth, AXIS, w=1.8, dash="5 4")
        g = polyfit(xs, ys, d)
        a.fn(g)
        a.dots(xs, ys, INK, 3.4)
        train = math.sqrt(sum((g(x) - y) ** 2 for x, y in zip(xs, ys)) / len(xs))
        tt = linspace(.03, .97, 200)
        true = math.sqrt(sum((g(x) - truth(x)) ** 2 for x in tt) / 200)
        f.text(137 + 248 * i, 220, f"RMSE train {vi(train, 2)}; so với hàm thật {vi(true, 2)}", 11.5, anchor="middle")
    f.text(380, 250, "12 điểm mô phỏng từ sin(2πx) (nét đứt) cộng nhiễu σ = 0,22.", 11, MUTED, "middle")
    return f


@figure
def ml_activations():
    f = Fig(720, 270, "Hàm kích hoạt và đạo hàm")
    sg = lambda x: 1 / (1 + math.exp(-x))
    fs = [(sg, lambda x: sg(x) * (1 - sg(x)), BLUE, "sigmoid"), (math.tanh, lambda x: 1 - math.tanh(x) ** 2, ORANGE, "tanh"),
          (lambda x: max(0, x), lambda x: 1 if x > 0 else 0, AQUA, "ReLU"), (lambda x: x * phi(x), lambda x: phi(x) + x * gauss(x), YELLOW, "GELU")]
    a = f.axes(45, 40, 260, 180, (-4, 4), (-1.2, 3), "Hàm kích hoạt", "x", "", range(-4, 5, 2), range(-1, 4))
    b = f.axes(350, 40, 260, 180, (-4, 4), (-.2, 1.3), "Đạo hàm", "x", "", range(-4, 5, 2), (0, .25, .5, 1), yfmt=vi)
    for g, d, c, _ in fs:
        a.fn(g, c)
        b.fn(d, c, 600)
    f.legend(630, 70, [(c, n) for *_, c, n in fs], 24)
    return f


@figure
def ml_roc():
    f = Fig(760, 290, "Ngưỡng phân loại, ROC và PR")
    mu, th, pi = 2.0, 1.0, .1
    tpr, fpr = (lambda t: 1 - phi(t - mu)), (lambda t: 1 - phi(t))
    a = f.axes(30, 40, 230, 190, (-3.5, 5.5), (0, .47), "Phân bố điểm số", "điểm số", "", range(-2, 6, 2), ())
    a.area(gauss, th, 4, ORANGE_L, opacity=1)
    a.fn(gauss, ORANGE)
    a.fn(lambda x: gauss(x, mu))
    a.vline(th, INK)
    a.text(0, .42, "âm", anchor="middle")
    a.text(2, .42, "dương", anchor="middle")
    a.text(1.08, .025, "FP", 11)
    ts = linspace(6, -4, 300)
    b = f.axes(305, 40, 190, 190, (0, 1), (0, 1), f"ROC, AUC = {vi(phi(mu / math.sqrt(2)), 3)}", "FPR", "TPR", (0, .5, 1), (0, .5, 1), xfmt=vi, yfmt=vi)
    b.line([0, 1], [0, 1], AXIS, 1.4, "5 4")
    b.line([fpr(t) for t in ts], [tpr(t) for t in ts])
    b.dots([fpr(th)], [tpr(th)], INK, 5)
    prec = lambda t: pi * tpr(t) / (pi * tpr(t) + (1 - pi) * fpr(t))
    c = f.axes(555, 40, 190, 190, (0, 1), (0, 1), "PR khi 10% là dương", "recall", "precision", (0, .5, 1), (0, .5, 1), xfmt=vi, yfmt=vi)
    c.hline(pi, AXIS)
    c.line([tpr(t) for t in ts], [prec(t) for t in ts])
    c.dots([tpr(th)], [prec(th)], INK, 5)
    f.text(380, 284, f"Chấm đen, cùng ngưỡng 1,0: TPR {vi(tpr(th), 2)}, FPR {vi(fpr(th), 2)}, nhưng precision chỉ {vi(prec(th), 2)} do mất cân bằng lớp.",
           11.5, MUTED, "middle")
    return f


@figure
def ml_backprop():
    f = Fig(700, 230, "Lan truyền ngược trên đồ thị tính toán")
    fw_c, bw_c = "#1757ac", "#c2500f"
    nodes = {"x": (50, 50, 34, "x = 2"), "w": (50, 120, 34, "w = 3"), "b": (50, 190, 34, "b = −4"), "m": (230, 85, 20, "×"),
             "p": (360, 120, 20, "+"), "r": (490, 120, 32, "ReLU"), "L": (630, 120, 45, "L = a²/2")}
    edges = [("x", "m", "", "∂L/∂x = 6"), ("w", "m", "", "∂L/∂w = 4"), ("m", "p", "6", "2"), ("b", "p", "", "∂L/∂b = 2"), ("p", "r", "2", "2"), ("r", "L", "a = 2", "2")]
    for a, b, fw, bw in edges:
        (xa, ya, ha, _), (xb, yb, hb, _) = nodes[a], nodes[b]
        f.arrow(xa + ha, ya, xb - hb, yb, MUTED, 1.5)
        mx, my = (xa + ha + xb - hb) / 2, (ya + yb) / 2
        if fw:
            f.text(mx, my - 9, fw, 12, fw_c, "middle", bold=True)
            f.text(mx, my + 20, bw, 12, bw_c, "middle", bold=True)
        else:
            f.text(mx, my + (-14 if a == "x" else 24), bw, 12, bw_c, "middle", bold=True)
    for k, (x, y, h, t) in nodes.items():
        leaf = k in "xwb"
        f.box(x, y, 2 * h, 36, t, GRAY_L if leaf else BLUE_L, MUTED if leaf else BLUE)
    f.text(690, 30, "xanh: giá trị lan truyền tiến", 12, fw_c, "end")
    f.text(690, 48, "cam: đạo hàm lan truyền ngược", 12, bw_c, "end")
    return f


# ---------------------------------------------------------------- 11 Toán rời rạc và thuật toán

@figure
def di_growth():
    f = Fig(600, 290, "Tốc độ tăng của các lớp độ phức tạp")
    sup = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
    a = f.axes(70, 25, 430, 215, (1, 1e4), (0, 10), "", "n", "số phép tính", (1, 10, 100, 1000, 10000), range(0, 11, 2), logx=True,
               yfmt=lambda v: "10" + str(v).translate(sup), xfmt=lambda v: f"{v:,}".replace(",", "."))
    lg = math.log10
    for g, c, n, at in ((lambda x: lg(max(math.log2(x), 1)), BLUE, "log n", 1.12), (lg, ORANGE, "n", 3.8),
                        (lambda x: lg(max(x * math.log2(x), 1)), AQUA, "n log n", 5.12), (lambda x: 2 * lg(x), YELLOW, "n²", 8),
                        (lambda x: 3 * lg(x), MUTED, "", 0), (lambda x: x * lg(2), RED, "", 0)):
        a.fn(g, c, 500, 2.2)
        if n:
            a.text(1e4, at, n, dx=8, dy=4)
    a.text(1700, 9.69, "n³", anchor="end", dx=-16, dy=4)
    a.text(30, 9.2, "2^{n}", anchor="end", dx=-6)
    return f


def grid_search(h_weight):
    """Tìm đường trên lưới 4 hướng, chi phí 1; h_weight = 0 là Dijkstra, 1 là A*."""
    W, H = 26, 13
    wall = {(9, y) for y in range(0, 9)} | {(17, y) for y in range(4, 13)}
    s, g = (3, 4), (23, 8)
    h = lambda p: h_weight * (abs(p[0] - g[0]) + abs(p[1] - g[1]))
    cost, came, closed, pq, tick = {s: 0}, {}, set(), [(h(s), 0, s)], 0
    while pq:
        _, _, u = heapq.heappop(pq)
        if u in closed:
            continue
        closed.add(u)
        if u == g:
            break
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            v = (u[0] + dx, u[1] + dy)
            if 0 <= v[0] < W and 0 <= v[1] < H and v not in wall and cost[u] + 1 < cost.get(v, 1e9):
                cost[v], came[v] = cost[u] + 1, u
                tick -= 1
                heapq.heappush(pq, (cost[v] + h(v), tick, v))
    path = [g]
    while path[-1] != s:
        path.append(came[path[-1]])
    return W, H, wall, s, g, closed, path


@figure
def di_astar():
    f = Fig(740, 250, "So sánh số ô phải mở của Dijkstra và A*")
    for i, (w, name) in enumerate(((0, "Dijkstra"), (1, "A* (h = Manhattan)"))):
        W, H, wall, s, g, closed, path = grid_search(w)
        ox, oy, c = 15 + 370 * i, 40, 13
        f.text(ox + W * c / 2, 26, f"{name}: mở {len(closed)} ô, đường dài {len(path) - 1}", 13, anchor="middle", bold=True)
        for x in range(W):
            for y in range(H):
                col = "#4a4a4a" if (x, y) in wall else "#9dc8f7" if (x, y) in closed else GRAY_L
                f.rect(ox + x * c, oy + y * c, c - 1, c - 1, col)
        f.path([(ox + (x + .5) * c, oy + (y + .5) * c) for x, y in path], ORANGE, 3)
        for p, t in ((s, "S"), (g, "G")):
            px, py = ox + (p[0] + .5) * c, oy + (p[1] + .5) * c
            f.circle(px, py, 8, INK)
            f.text(px, py + 4, t, 11, "#fff", "middle", halo=False, bold=True)
    for x, c, t in ((170, "#9dc8f7", "ô đã mở"), (280, "#4a4a4a", "vật cản")):
        f.rect(x, 227, 13, 13, c)
        f.text(x + 20, 238, t, 12)
    f.path([(385, 234), (405, 234)], ORANGE, 3)
    f.text(412, 238, "đường đi ngắn nhất", 12)
    return f


@figure
def di_twos():
    f = Fig(680, 300, "Bù hai 4 bit trên vòng tròn số")
    cx, cy, r = 160, 145, 92
    f.circle(cx, cy, r, "none", AXIS, 1.6)
    for k in range(16):
        t = PI / 2 - 2 * PI * k / 16
        v = k if k < 8 else k - 16
        f.circle(cx + r * math.cos(t), cy - r * math.sin(t), 5, BLUE if v >= 0 else ORANGE, "#fff")
        f.text(cx + (r + 20) * math.cos(t), cy - (r + 20) * math.sin(t) + 4, vi(v), 13, anchor="middle", bold=True)
        f.text(cx + (r - 24) * math.cos(t), cy - (r - 20) * math.sin(t) + 4, f"{k:04b}", 10, MUTED, "middle")
    bx = PI / 2 - 2 * PI * 7.5 / 16
    f.path([(cx + (r - 12) * math.cos(bx), cy - (r - 12) * math.sin(bx)), (cx + (r + 45) * math.cos(bx), cy - (r + 45) * math.sin(bx))], RED, 2)
    f.text(cx + 36, 290, "tràn giữa 7 và −8", 12)
    f.text(330, 48, "Số N bit, bù hai", 14, bold=True)
    for i, t in enumerate(("Dải giá trị: −2^{N−1} … 2^{N−1} − 1", "Đổi dấu: đảo mọi bit rồi cộng 1", "Trừ là cộng với số đối: cùng một mạch cộng",
                           "int8: −128…127;  int16: −32768…32767", "7 + 1 = 0111 + 0001 = 1000 = −8 (tràn)", "Trong C, tràn số có dấu là hành vi không",
                           "xác định; số không dấu thì quay vòng.")):
        f.text(330, 78 + 24 * i - (5 if i == 6 else 0), t, 13)
    f.circle(338, 258, 5, BLUE, "#fff")
    f.text(350, 262, "không âm", 12)
    f.circle(438, 258, 5, ORANGE, "#fff")
    f.text(450, 262, "âm (bit cao nhất = 1)", 12)
    return f


# ---------------------------------------------------------------- 12 Lý thuyết thông tin, truyền thông, mạng

@figure
def co_entropy():
    f = Fig(720, 280, "Entropy nhị phân và dung lượng kênh Shannon")
    h = lambda p: 0 if p in (0, 1) else -p * math.log2(p) - (1 - p) * math.log2(1 - p)
    a = f.axes(55, 40, 260, 185, (0, 1), (0, 1.1), "Entropy của biến nhị phân", "p", "H(p) (bit)", (0, .25, .5, .75, 1), (0, .5, 1), xfmt=vi, yfmt=vi)
    a.fn(h)
    a.dots([.5, .11], [1, h(.11)], INK)
    a.text(.5, 1, "đồng xu cân: 1 bit", anchor="middle", dy=42)
    a.text(.11, h(.11), "H(0,11) ≈ 0,5", dx=10, dy=5)
    b = f.axes(400, 40, 290, 185, (-10, 40), (0, 14), "Giới hạn Shannon: log₂(1 + SNR)", "SNR (dB)", "bit/s/Hz", range(-10, 41, 10), range(0, 15, 2))
    b.fn(lambda s: math.log2(1 + 10 ** (s / 10)))
    b.dots([0, 30], [1, math.log2(1001)], INK)
    b.text(0, 1, "0 dB: 1", anchor="end", dx=-4, dy=-9)
    b.text(30, 9.97, "30 dB: 9,97", anchor="end", dx=-10)
    return f


@figure
def co_queue():
    f = Fig(660, 290, "Thời gian trong hệ thống theo độ tải")
    a = f.axes(60, 25, 400, 215, (0, 1), (0, 20), "", "độ tải ρ = λ/μ", "thời gian / thời gian phục vụ", (0, .2, .4, .6, .8, 1), (0, 5, 10, 15, 20), xfmt=vi)
    a.fn(lambda p: 1 / (1 - p), BLUE, 500, hi=.96)
    a.fn(lambda p: 1 + p / (2 * (1 - p)), ORANGE, 500, hi=.98)
    a.dots([.5, .8, .9], [2, 5, 10], INK)
    for p, v in ((.5, 2), (.8, 5), (.9, 10)):
        a.text(p, v, f"{v}×", anchor="end", dx=-8, dy=-4, bold=True)
    f.legend(480, 60, [(BLUE, "M/M/1: 1/(1 − ρ)"), (ORANGE, "M/D/1")], 24)
    f.text(480, 125, "M/M/1 từ 50% lên 90% tải:", 12, MUTED)
    f.text(480, 143, "trễ trung bình tăng 5 lần.", 12, MUTED)
    return f


@figure
def co_subnet():
    f = Fig(720, 250, "Chia 192.168.10.0/24 bằng VLSM")
    f.text(20, 26, "192.168.10.0/24 = 256 địa chỉ", 13, bold=True)
    x0, w = 20, 680
    parts = [(0, 128, "/25 văn phòng", "126 host", BLUE_L, BLUE), (128, 64, "/26 camera", "62 host", ORANGE_L, ORANGE),
             (192, 32, "/27 robot", "30 host", AQUA_L, AQUA), (224, 32, "/27 dự phòng", "30 host", GRAY_L, AXIS)]
    for s, n, t, u, fill, c in parts:
        x, ww = x0 + w * s / 256, w * n / 256 - 2
        f.rect(x, 40, ww, 56, fill, c, 1.2, 3)
        f.text(x + ww / 2, 64, t, 11.5, anchor="middle", halo=False, bold=True)
        f.text(x + ww / 2, 82, u, 12, anchor="middle", halo=False)
        f.text(x, 113, f".{s}", 11, MUTED)
    f.text(x0 + w, 113, ".255", 11, MUTED, "end")
    f.text(20, 150, "Địa chỉ 192.168.10.150/26 thuộc mạng nào?", 13, bold=True)
    for r, (lab, o) in enumerate((("150 =", 150), ("mask 192 =", 192), ("AND = 128 =", 128))):
        y = 175 + 24 * r
        f.text(130, y + 4, lab, 12, anchor="end")
        for b in range(8):
            net = b < 2
            f.rect(142 + 26 * b, y - 12, 24, 20, BLUE_L if net else GRAY_L, BLUE if net else AXIS, 1, 2)
            f.text(154 + 26 * b, y + 3, str(o >> (7 - b) & 1), 12, anchor="middle", halo=False)
    f.text(370, 178, "Hai bit đầu của octet cuối thuộc phần mạng.", 12)
    f.text(370, 202, "Mạng: 192.168.10.128/26", 12)
    f.text(370, 226, "Broadcast: 192.168.10.191", 12)
    return f


@figure
def co_linkbudget():
    f = Fig(720, 300, "Quỹ công suất đường truyền Wi-Fi")
    fspl = 20 * math.log10(.05) + 20 * math.log10(5500) + 32.44
    levels = [("Phát", 20), ("− cáp 1 dB", 19), ("+ anten 5 dBi", 24), (f"− FSPL {vi(fspl, 1)} dB", 24 - fspl), ("+ anten 2 dBi", 26 - fspl)]
    a = f.axes(60, 30, 630, 205, (-.5, 4.5), (-100, 40), "", "", "công suất (dBm)", (), range(-100, 41, 20))
    a.hline(-70, MUTED)
    a.text(-.45, -70, "mức thu yêu cầu −70 dBm", 12, MUTED, dy=-6)
    for i, (t, v) in enumerate(levels):
        a.line([i - .32, i + .32], [v, v], BLUE, 4)
        if i:
            prev = levels[i - 1][1]
            a.line([i - .68, i - .32], [prev, prev], AXIS, 1.2)
            if abs(prev - v) > 20:
                a.arrow(i - .32, prev, i - .32, v, ORANGE, 1.8)
        a.text(i, v, vi(v, 1), 12, anchor="middle", dy=-8, bold=True)
        f.text(a.px(i), 254, t, 12, anchor="middle")
    rx = levels[-1][1]
    f.text(375, 286, f"50 m, 5500 MHz, tầm nhìn thẳng. Dự phòng fading = {vi(rx, 1)} − (−70) = {vi(rx + 70, 1)} dB", 12, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 13 LLM và RAG

@figure
def llm_kvcache():
    f = Fig(700, 290, "Bộ nhớ KV cache theo độ dài ngữ cảnh")
    gib = lambda t, b=1: t * b / 8  # t nghìn token (1k = 1024), 128 KiB mỗi token
    a = f.axes(60, 25, 440, 215, (0, 128), (0, 36), "", "độ dài ngữ cảnh (k token, 1k = 1024)", "GiB", range(0, 129, 32), range(0, 37, 8),
               xfmt=lambda v: f"{v:g}k" if v else "0")
    a.fn(gib, BLUE)
    a.fn(lambda t: gib(t, 2), ORANGE)
    w = 16e9 / 2 ** 30
    a.hline(w, INK, "6 4", 1.6)
    a.text(2, w, f"trọng số 8B fp16 ≈ {vi(w, 1)} GiB", 12, dy=-7)
    a.dots([8, 128], [1, 16], INK)
    a.text(8, 1, "8k: 1 GiB", dx=8, dy=-6)
    a.text(128, 16, "128k: 16 GiB", anchor="end", dx=-10, dy=-4)
    f.legend(520, 60, [(BLUE, "KV cache, 1 chuỗi"), (ORANGE, "KV cache, 2 chuỗi")], 24)
    f.text(520, 125, "32 tầng × 8 đầu KV × 128", 12, MUTED)
    f.text(520, 143, "× 2 (K và V) × 2 byte", 12, MUTED)
    f.text(520, 161, "= 128 KiB mỗi token", 12, MUTED)
    f.text(520, 195, "Từ khoảng 120k token, KV cache", 12, MUTED)
    f.text(520, 213, "của một chuỗi lớn hơn trọng số.", 12, MUTED)
    return f


@figure
def llm_temperature():
    f = Fig(740, 285, "Softmax với ba nhiệt độ trên cùng bộ logit")
    z = [3.0, 2.2, 1.5, 1.0, 0.3, -0.5]
    for i, tau in enumerate((.5, 1.0, 2.0)):
        e = [math.exp(v / tau) for v in z]
        p = [v / sum(e) for v in e]
        a = f.axes(45 + 240 * i, 40, 190, 165, (-.6, 5.6), (0, .9), f"τ = {vi(tau)}", "token (xếp theo logit)", "xác suất" if i == 0 else "",
                   range(6), (0, .3, .6, .9) if i == 0 else (), xfmt=lambda v: str(int(v) + 1), yfmt=vi)
        a.bars(range(6), p, .7, [BLUE, ORANGE, YELLOW][i])
        a.text(0, p[0], vi(p[0], 2), 12, anchor="middle", dy=-6, bold=True)
    f.text(370, 276, "logit = 3,0; 2,2; 1,5; 1,0; 0,3; −0,5. Chia logit cho τ rồi lấy softmax.", 12, MUTED, "middle")
    return f


@figure
def llm_rag():
    f = Fig(760, 250, "Luồng RAG với truy hồi lai")
    f.text(20, 24, "Ngoại tuyến", 12, MUTED, bold=True)
    for x, t in ((85, "Tài liệu"), (235, "Phân tích|và chia đoạn"), (395, "Embedding|+ chỉ mục BM25"), (560, "Kho vector|và chỉ mục"),):
        f.box(x, 62, 120 if x != 395 else 140, 46, t, GRAY_L, AXIS)
    for x1, x2 in ((145, 175), (295, 325), (465, 500)):
        f.arrow(x1, 62, x2, 62, MUTED, 1.4)
    f.text(20, 122, "Mỗi câu hỏi", 12, MUTED, bold=True)
    y1, y2, ym = 150, 210, 180
    f.box(70, ym, 90, 44, "Câu hỏi")
    f.box(200, y1, 100, 36, "BM25", ORANGE_L, ORANGE)
    f.box(200, y2, 100, 36, "Vector", ORANGE_L, ORANGE)
    f.box(330, ym, 80, 44, "RRF", AQUA_L, AQUA)
    f.box(455, ym, 120, 44, "Rerank|cross-encoder", AQUA_L, AQUA)
    f.box(590, ym, 90, 44, "LLM")
    f.box(705, ym, 90, 44, "Trả lời|+ trích dẫn")
    for yy in (y1, y2):
        f.arrow(115, ym, 148, yy, INK, 1.4)
        f.arrow(250, yy, 288, ym, INK, 1.4)
    for x1, x2 in ((370, 393), (515, 543), (635, 658)):
        f.arrow(x1, ym, x2, ym, INK, 1.4)
    f.path([(560, 85), (560, 105), (200, 105), (200, 130)], MUTED, 1.2, "4 3")
    f.text(380, 99, "top 50–100 mỗi nhánh", 11, MUTED, "middle")
    f.text(455, 222, "giữ top 5–10", 11, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 14 Vi điều khiển và RTOS

@figure
def mc_pwm():
    f = Fig(700, 270, "PWM căn cạnh: bộ đếm và ngưỡng CCR")
    arr, ccr = 100, 35
    a = f.axes(70, 25, 560, 130, (0, 3), (0, 115), "", "", "CNT", (), (0, ccr, arr), yfmt=lambda v: {0: "0", ccr: "CCR", arr: "ARR"}[v])
    xs, ys = [], []
    for k in range(3):
        xs += [k, k + 1, k + 1]
        ys += [0, arr, 0]
    a.line(xs, ys, BLUE, 2)
    a.hline(ccr, ORANGE, "6 4", 1.6)
    b = f.axes(70, 180, 560, 50, (0, 3), (-.2, 1.3), "", "thời gian (chu kỳ PWM)", "ra", range(4), ())
    ox, oy = [], []
    for k in range(3):
        d = k + ccr / arr
        ox += [k, k, d, d]
        oy += [0, 1, 1, 0]
    ox.append(3)
    oy.append(0)
    b.line(ox, oy, INK, 2)
    b.text(.175, 1, "duty = CCR/(ARR+1)", 12, anchor="start", dy=-6)
    f.text(640, 70, "update", 11, MUTED)
    f.text(640, 84, "event", 11, MUTED)
    return f


@figure
def mc_uart():
    f = Fig(720, 190, "Khung UART 8N1 truyền ký tự 'A' (0x41), bit thấp trước")
    bits = [("nghỉ", 1), ("start", 0)] + [(f"D{i}", (0x41 >> i) & 1) for i in range(8)] + [("stop", 1), ("nghỉ", 1)]
    x0, w, hi, lo = 30, 55, 60, 120
    pts = []
    for i, (name, v) in enumerate(bits):
        y = hi if v else lo
        pts += [(x0 + i * w, y), (x0 + (i + 1) * w, y)]
        if 0 < i < len(bits) - 1:
            f.rect(x0 + i * w, 45, w, 90, BLUE_L if name.startswith("D") else ORANGE_L if name == "start" else AQUA_L, "none", 0)
        f.text(x0 + (i + .5) * w, 155, name, 12, anchor="middle")
        if name.startswith("D"):
            f.text(x0 + (i + .5) * w, 40, str(v), 12, MUTED, "middle")
        f.path([(x0 + i * w, 45), (x0 + i * w, 135)], GRAY_L, 1)
    f.path(pts, INK, 2.2)
    f.text(x0 + 6.5 * w, 180, "10 bit cho mỗi byte: 115200 baud = 11520 byte/s; bộ thu lấy mẫu ở giữa mỗi bit", 12, MUTED, "middle")
    return f


@figure
def mc_inversion():
    f = Fig(740, 330, "Đảo ưu tiên, không và có kế thừa ưu tiên")
    rows = {"H": 0, "M": 1, "L": 2}
    cols = {"H": BLUE, "M": YELLOW, "L": AQUA}
    cases = [("Không kế thừa: H chờ 6 đơn vị", [("L", 0, 1, 0), ("L", 1, 2, 1), ("H", 2, 3, 0), ("L", 3, 4, 1), ("M", 4, 8, 0), ("L", 8, 9, 1),
                                               ("H", 9, 11, 1), ("L", 11, 12, 0)], (3, 9)),
             ("Kế thừa ưu tiên: H chờ 2 đơn vị", [("L", 0, 1, 0), ("L", 1, 2, 1), ("H", 2, 3, 0), ("L", 3, 5, 1), ("H", 5, 7, 1), ("M", 7, 11, 0),
                                                  ("L", 11, 12, 0)], (3, 5))]
    x0, sc = 60, 52
    for k, (title, segs, wait) in enumerate(cases):
        y0 = 40 + 140 * k
        f.text(x0, y0 - 10, title, 13, bold=True)
        for name, r in rows.items():
            y = y0 + r * 28
            f.text(x0 - 10, y + 17, name, 13, anchor="end", bold=True)
            f.path([(x0, y + 24), (x0 + 12 * sc, y + 24)], GRID, 1)
        for name, a, b, crit in segs:
            y = y0 + rows[name] * 28
            f.rect(x0 + a * sc, y + 4, (b - a) * sc - 1, 20, ORANGE if crit else cols[name], "none", 0, 2)
        f.path([(x0 + wait[0] * sc, y0 + 14), (x0 + wait[1] * sc, y0 + 14)], RED, 2, "5 4")
        f.text(x0 + (wait[0] + wait[1]) / 2 * sc, y0 + 2, "H bị chặn", 11, RED, "middle")
        if k == 1:
            f.text(x0 + 4 * sc, y0 + 2 * 28 + 38, "L chạy với ưu tiên của H", 11, MUTED, "middle")
    for i in range(13):
        f.text(x0 + i * sc, 310, str(i), 11, MUTED, "middle")
    f.rect(560, 18, 14, 14, ORANGE)
    f.text(580, 30, "giữ mutex (đoạn găng)", 12)
    return f


# ---------------------------------------------------------------- 15 Giao thức mạng

@figure
def np_encap():
    f = Fig(760, 210, "Một gói TCP/IPv4 đầy MTU trên Ethernet")
    segs = [("Preamble|+SFD", 8, GRAY_L, AXIS, 70), ("Ethernet|header", 14, BLUE_L, BLUE, 80), ("IPv4", 20, ORANGE_L, ORANGE, 70),
            ("TCP", 20, AQUA_L, AQUA, 70), ("Dữ liệu (MSS)", 1460, "#ffffff", INK, 260), ("FCS", 4, BLUE_L, BLUE, 50), ("IFG", 12, GRAY_L, AXIS, 60)]
    x, y = 20, 70
    pos = []
    for name, n, fill, c, w in segs:
        f.box(x + w / 2, y, w - 2, 50, name, fill, c, 12)
        f.text(x + w / 2, y + 42, f"{n} B", 12, MUTED, "middle")
        pos.append((x, x + w))
        x += w
    for (a, b), t, yy in (((pos[1][0], pos[5][1]), "khung Ethernet: 1518 B (64–1518)", 140), ((pos[2][0], pos[4][1]), "gói IP = MTU 1500 B", 165),
                         ((pos[3][0], pos[4][1]), "đoạn TCP", 190)):
        f.path([(a + 1, yy - 12), (a + 1, yy - 6), (b - 1, yy - 6), (b - 1, yy - 12)], INK, 1.2)
        f.text((a + b) / 2, yy + 8, t, 12, anchor="middle")
    f.text(20, 26, "Trên dây: 8 + 1518 + 12 = 1538 B cho 1460 B dữ liệu → hiệu suất tối đa 94,9%", 13, bold=True)
    return f


@figure
def np_tcp():
    f = Fig(680, 360, "Vòng đời một kết nối TCP")
    cx, sx = 210, 520
    f.text(cx, 24, "Client", 13, anchor="middle", bold=True)
    f.text(sx, 24, "Server", 13, anchor="middle", bold=True)
    f.path([(cx, 34), (cx, 340)], AXIS, 1.4)
    f.path([(sx, 34), (sx, 340)], AXIS, 1.4)
    msgs = [(45, True, "SYN", BLUE), (75, False, "SYN-ACK", BLUE), (105, True, "ACK (+ dữ liệu)", BLUE), (145, True, "dữ liệu", INK),
            (175, False, "ACK, dữ liệu", INK), (220, True, "FIN", ORANGE), (250, False, "ACK", ORANGE), (275, False, "FIN", ORANGE), (305, True, "ACK", ORANGE)]
    for y, right, t, c in msgs:
        a, b = (cx, sx) if right else (sx, cx)
        f.arrow(a, y, b, y + 22, c, 1.6)
        f.text((cx + sx) / 2, y + 8, t, 12, c, "middle")
    f.path([(30, 45), (36, 45), (36, 97), (30, 97)], MUTED, 1.2)
    f.text(42, 75, "1 RTT", 12, MUTED)
    for y, t in ((40, "SYN_SENT"), (110, "ESTABLISHED"), (225, "FIN_WAIT"), (325, "TIME_WAIT (2 MSL)")):
        f.text(cx - 8, y + 12 if y > 40 else y + 16, t, 10.5, MUTED, "end")
    for y, t in ((80, "SYN_RCVD"), (255, "CLOSE_WAIT"), (295, "LAST_ACK")):
        f.text(sx + 8, y + 12, t, 10.5, MUTED)
    return f


@figure
def np_cwnd():
    f = Fig(720, 290, "Cửa sổ tắc nghẽn TCP Reno (mô phỏng)")
    cap, cwnd, ss = 80, 10.0, 64.0
    xs, ys, losses, to = [], [], [], None
    for t in range(61):
        xs.append(t)
        ys.append(cwnd)
        if t == 44:
            to = (t, cwnd)
            ss, cwnd = cwnd / 2, 1.0
        elif cwnd >= cap:
            losses.append((t, cwnd))
            ss = cwnd = cwnd / 2
        elif cwnd < ss:
            cwnd = min(cwnd * 2, ss)
        else:
            cwnd += 1
    a = f.axes(60, 25, 460, 215, (0, 60), (0, 90), "", "thời gian (RTT)", "cwnd (MSS)", range(0, 61, 10), range(0, 91, 20))
    a.hline(cap, RED, "6 4", 1.4)
    a.text(1, cap, "dung lượng đường + bộ đệm", 11, RED, dy=-6)
    sx, sy = [], []
    for i in range(len(xs) - 1):
        sx += [xs[i], xs[i + 1]]
        sy += [ys[i], ys[i]]
    a.line(sx, sy, BLUE, 2.2)
    a.dots([p[0] for p in losses], [p[1] for p in losses], ORANGE, 4.5)
    a.dots([to[0]], [to[1]], RED, 4.5)
    a.text(5, 22, "slow start", 12, dx=4)
    f.circle(545, 70, 4.5, "#fff", ORANGE, 1.2)
    f.text(557, 74, "3 ACK trùng: cwnd ÷ 2", 12)
    f.circle(545, 96, 4.5, "#fff", RED, 1.2)
    f.text(557, 100, "hết RTO: cwnd = 1,", 12)
    f.text(557, 118, "slow start lại", 12)
    f.text(545, 155, "Răng cưa AIMD: thông lượng", 12, MUTED)
    f.text(545, 173, "trung bình ≈ 3/4 đỉnh.", 12, MUTED)
    return f


# ---------------------------------------------------------------- 16 Bản đồ và lập kế hoạch robot

@figure
def rb_logodds():
    f = Fig(720, 280, "Xác suất chiếm của một ô: 8 lần trúng rồi 12 lần trượt")
    lo, lf = math.log(.7 / .3), math.log(.4 / .6)
    seq = [lo] * 8 + [lf] * 12
    a = f.axes(60, 30, 450, 200, (0, 20), (0, 1), "", "số lần quan sát", "p(chiếm)", range(0, 21, 4), (0, .25, .5, .75, 1), xfmt=lambda v: f"{v:g}", yfmt=vi)
    for clamp, c in ((None, ORANGE), (3.5, BLUE)):
        l, ps = 0.0, [.5]
        for d in seq:
            l += d
            if clamp:
                l = max(-2.0, min(clamp, l))
            ps.append(1 / (1 + math.exp(-l)))
        a.line(list(range(21)), ps, c, 2.2)
        a.dots(list(range(21)), ps, c, 3)
    a.hline(.5, MUTED)
    a.vline(8, AXIS)
    a.text(4, .08, "trúng", 12, MUTED, "middle")
    a.text(14, .08, "trượt (vật đã đi)", 12, MUTED, "middle")
    f.legend(530, 70, [(ORANGE, "không kẹp"), (BLUE, "kẹp l ∈ [−2; 3,5]")], 24)
    f.text(530, 135, "Không kẹp: l lên 6,78 nên cần", 12, MUTED)
    f.text(530, 153, "17 lần trượt mới về dưới 0,5.", 12, MUTED)
    f.text(530, 180, "Có kẹp: chỉ cần 9 lần.", 12, MUTED)
    return f


@figure
def rb_inflation():
    f = Fig(720, 290, "Chi phí inflation của costmap Nav2")
    rins = .3
    a = f.axes(60, 25, 450, 215, (0, 2.2), (0, 260), "", "khoảng cách tới vật cản d (m)", "chi phí", (0, .3, .45, 1, 1.5, 2), (0, 50, 100, 150, 200, 253),
               xfmt=vi)
    a.area(lambda d: 260, 0, rins, GRAY_L, opacity=1)
    a.text(.15, 235, "253", 12, anchor="middle", bold=True)
    for k, rinf, c, dash in ((3, .55, MUTED, "5 4"), (3, rins + math.log(252) / 3, BLUE, ""), (10, rins + math.log(252) / 10, ORANGE, "")):
        a.fn(lambda d, k=k: 252 * math.exp(-k * (d - rins)), c, dash=dash, lo=rins, hi=rinf)
        a.line([rinf, rinf], [252 * math.exp(-k * (rinf - rins)), 0], c, 2.2, dash)
    a.vline(.45, INK)
    a.dots([.45, .45], [252 * math.exp(-3 * .15), 252 * math.exp(-1.5)], INK)
    a.text(.45, 160, "160", 12, dx=8, dy=4, bold=True)
    a.text(.45, 56, "56", 12, dx=8, dy=4, bold=True)
    f.legend(530, 60, [(BLUE, "k = 3, r_{infl} = 2,14 m"), (ORANGE, "k = 10, r_{infl} = 0,85 m"), (MUTED, "k = 3, r_{infl} = 0,55 m")], 24)
    f.text(530, 145, "Đường xám: chi phí rơi từ 119", 12, MUTED)
    f.text(530, 163, "về 0 ở biên, tạo vách.", 12, MUTED)
    f.text(530, 195, "Đường dọc: tâm cửa 0,9 m", 12, MUTED)
    f.text(530, 213, "khi r_{ins} = 0,3 m.", 12, MUTED)
    return f


@figure
def rb_purepursuit():
    f = Fig(620, 300, "Pure Pursuit: cung tròn qua điểm mục tiêu")
    s, ox, oy = 330, 90, 250
    P = lambda x, y: (ox + s * x, oy - s * y)
    L, yl = .6, .3
    xl, R = math.sqrt(L * L - yl * yl), L * L / (2 * yl)
    f.path([P(L * math.cos(t), L * math.sin(t)) for t in linspace(-.35, 1.2, 80)], AXIS, 1.3, "5 4")
    f.path([P(x, yl * (x / xl) ** 2) for x in linspace(-.15, .8, 60)], MUTED, 2.5)
    f.path([P(R * math.cos(t), R + R * math.sin(t)) for t in linspace(-PI / 2, -PI / 2 + 2 * math.asin(L / (2 * R)), 60)], BLUE, 2.4)
    f.arrow(*P(0, 0), *P(.28, 0), INK, 2)
    f.path([P(0, 0), P(xl, yl)], ORANGE, 1.6, "4 3")
    f.path([P(xl, yl), P(xl, 0)], ORANGE, 1.4)
    f.circle(*P(0, 0), 7, INK)
    f.circle(*P(xl, yl), 6, ORANGE, "#fff")
    f.text(*P(xl - .08, yl / 2), "y_{L}", 13, ORANGE)
    f.text(*P(.27, .17), "L", 13, ORANGE)
    f.text(*P(.13, .03), "α", 13)
    f.text(*P(.05, -.08), "hướng robot (x)", 12)
    f.text(*P(xl + .03, yl + .04), "điểm mục tiêu", 12)
    f.text(*P(.72, .5), "đường cần bám", 12, MUTED)
    f.text(*P(-.05, .57), "vòng lookahead", 12, MUTED)
    f.text(*P(.6, .06), "cung bán kính R = L²/(2y_{L})", 12, BLUE)
    f.text(450, 285, "L = 0,6 m, y_{L} = 0,3 m → R = 0,6 m", 12, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 17 Xử lý ảnh

@figure
def ip_otsu():
    f = Fig(720, 280, "Ngưỡng Otsu trên histogram hai đỉnh")
    hist = [.65 * gauss(v, 70, 15) + .35 * gauss(v, 170, 20) for v in range(256)]
    tot = sum(hist)
    p = [h / tot for h in hist]
    mu_t = sum(i * q for i, q in enumerate(p))
    best, sb = 0, []
    w0 = m0 = 0.0
    for t in range(256):
        w0 += p[t]
        m0 += t * p[t]
        w1 = 1 - w0
        v = 0 if w0 < 1e-9 or w1 < 1e-9 else (mu_t * w0 - m0) ** 2 / (w0 * w1)
        sb.append(v)
        if v > sb[best]:
            best = t
    a = f.axes(60, 25, 460, 210, (0, 255), (0, max(p) * 1.15), "", "mức xám", "tần suất", (0, 64, 128, 192, 255), ())
    a.bars([i + 2 for i in range(0, 256, 4)], [sum(p[i:i + 4]) / 4 for i in range(0, 256, 4)], 3.4, BLUE_L, BLUE_L)
    a.fn(lambda v: p[min(255, int(v))], BLUE, 256, 1.6)
    m = max(sb)
    a.line(list(range(256)), [v / m * max(p) for v in sb], ORANGE, 2)
    a.vline(best, INK, "", 1.8)
    a.text(best, max(p) * 1.08, f"t = {best}", 12, dx=6, bold=True)
    f.legend(540, 60, [(BLUE, "histogram"), (ORANGE, "σ_{B}²(t), chuẩn hóa")], 24)
    f.text(540, 125, "Mô phỏng: 65% nền N(70; 15)", 12, MUTED)
    f.text(540, 143, "và 35% vật N(170; 20).", 12, MUTED)
    f.text(540, 170, "Otsu chọn t làm σ_{B}² lớn nhất.", 12, MUTED)
    return f


@figure
def ip_edge():
    f = Fig(720, 300, "Đạo hàm khuếch đại nhiễu")
    rnd = random.Random(3)
    n = 200
    sig = [(1.0 if i >= 100 else 0.0) + rnd.gauss(0, .06) for i in range(n)]
    d_raw = [0.0] + [sig[i] - sig[i - 1] for i in range(1, n)]
    s = 4.0
    ker = [-k / (s ** 3 * math.sqrt(2 * PI)) * math.exp(-k * k / (2 * s * s)) for k in range(-12, 13)]
    d_s = [sum(ker[j + 12] * sig[min(n - 1, max(0, i - j))] for j in range(-12, 13)) for i in range(n)]
    a = f.axes(50, 40, 280, 185, (0, 200), (-.3, 1.3), "Tín hiệu bậc có nhiễu", "vị trí (pixel)", "", range(0, 201, 50), (0, 1))
    a.line(list(range(n)), sig, BLUE, 1.4)
    b = f.axes(400, 40, 290, 185, (0, 200), (-.25, .3), "Đạo hàm", "vị trí (pixel)", "", range(0, 201, 50), (0, .1, .2), yfmt=vi)
    b.line(list(range(n)), d_raw, AXIS, 1.2)
    b.line(list(range(n)), d_s, ORANGE, 2.2)
    f.path([(420, 286), (438, 286)], AXIS, 2.4)
    f.text(444, 290, "sai phân trực tiếp", 12)
    f.path([(570, 286), (588, 286)], ORANGE, 2.4)
    f.text(594, 290, "đạo hàm Gauss, σ = 4", 12)
    return f


def morph(img, op):
    H, W = len(img), len(img[0])
    get = lambda y, x: img[y][x] if 0 <= y < H and 0 <= x < W else 0
    agg = min if op == "e" else max
    return [[agg(get(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) for x in range(W)] for y in range(H)]


@figure
def ip_morphology():
    f = Fig(740, 175, "Hình thái học với phần tử cấu trúc 3 × 3")
    W, H = 14, 10
    img = [[1 if 2 <= x <= 9 and 2 <= y <= 7 else 0 for x in range(W)] for y in range(H)]
    img[4][5] = img[5][6] = 0
    img[4][10] = img[4][11] = 1
    img[1][12] = 1
    ero, dil = morph(img, "e"), morph(img, "d")
    panels = [("Gốc", img), ("Co", ero), ("Giãn", dil), ("Mở", morph(ero, "d")), ("Đóng", morph(dil, "e"))]
    c = 9
    for k, (name, m) in enumerate(panels):
        ox = 15 + 145 * k
        f.text(ox + W * c / 2, 24, name, 13, anchor="middle", bold=True)
        for y in range(H):
            for x in range(W):
                on = m[y][x]
                changed = on != img[y][x]
                col = (ORANGE if changed else BLUE) if on else (RED if changed else GRAY_L)
                f.rect(ox + x * c, 36 + y * c, c - 1, c - 1, col)
    for x, col, t in ((170, BLUE, "pixel vật"), (270, ORANGE, "được thêm"), (380, RED, "bị xóa")):
        f.rect(x, 150, 11, 11, col)
        f.text(x + 17, 160, t, 12)
    return f


# ---------------------------------------------------------------- 08 (mở rộng): độ sâu và bundle adjustment

def line_hit(p1, a1, p2, a2):
    """Giao của hai tia: từ p1 theo góc a1, từ p2 theo góc a2."""
    d1, d2 = (math.cos(a1), math.sin(a1)), (math.cos(a2), math.sin(a2))
    den = d1[0] * d2[1] - d1[1] * d2[0]
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return p1[0] + t * d1[0], p1[1] + t * d1[1]


@figure
def ge_triangulation():
    f = Fig(720, 300, "Vùng bất định khi tam giác hóa theo góc thị sai")
    X, dl = (0.0, 4.0), math.radians(.5)
    for k, (b, name) in enumerate(((3.0, "baseline rộng"), (.6, "baseline hẹp"))):
        ox = 40 + 350 * k
        sc = 45
        P = lambda x, y: (ox + 140 + sc * x, 262 - sc * y)
        c1, c2 = (-b / 2, 0.0), (b / 2, 0.0)
        a1, a2 = math.atan2(X[1] - c1[1], X[0] - c1[0]), math.atan2(X[1] - c2[1], X[0] - c2[0])
        par = math.degrees(abs(a1 - a2))
        poly = [line_hit(c1, a1 + s1 * dl, c2, a2 + s2 * dl) for s1, s2 in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        for c, a in ((c1, a1), (c2, a2)):
            for s_ in (-1, 1):
                end = line_hit(c, a + s_ * dl, (0, 4.75), 0.0)
                f.path([P(*c), P(*end)], AXIS, 1, "4 3")
            f.path([P(*c), P(*line_hit(c, a, (0, 4.75), 0.0))], BLUE, 1.6)
            f.rect(P(*c)[0] - 9, P(*c)[1] - 2, 18, 12, INK)
        f.path([P(*q) for q in poly], ORANGE, 1.6, fill=ORANGE_L, close=True)
        depth = max(q[1] for q in poly) - min(q[1] for q in poly)
        ix, iy, z = ox + 250, 145, 3 * sc
        f.rect(ix - 40, iy - 85, 80, 170, "#fff", AXIS, 1, 4)
        f.path([(ix + z * (q[0] - X[0]), iy - z * (q[1] - X[1])) for q in poly], ORANGE, 1.6, fill=ORANGE_L, close=True)
        f.circle(ix, iy, 2.5, INK, INK)
        f.text(ix, iy + 100, "phóng to × 3", 11, MUTED, "middle")
        f.path([P(*X), (ix - 40, iy)], AXIS, 1, "2 3")
        f.text(ox + 140, 20, f"{name}: thị sai {vi(par, 1)}°", 13, anchor="middle", bold=True)
        f.text(ox + 140, 284, f"bất định theo chiều sâu ≈ {vi(depth, 2)} m (điểm ở 4 m, sai số tia ±0,5°)", 11.5, MUTED, "middle")
    return f


@figure
def ge_stereo():
    f = Fig(700, 280, "Sai số độ sâu stereo, f = 700 px, σ_d = 0,25 px")
    a = f.axes(60, 25, 430, 205, (0, 10), (0, .6), "", "khoảng cách Z (m)", "σ_{Z} (m)", range(0, 11, 2), (0, .1, .2, .3, .4, .5, .6), yfmt=vi)
    for B, c in ((.06, ORANGE), (.12, BLUE), (.24, AQUA)):
        a.fn(lambda z, B=B: z * z / (700 * B) * .25, c)
    a.dots([5], [25 / 84 * .25], INK)
    a.text(5, 25 / 84 * .25, f"5 m: {vi(25 / 84 * .25 * 100, 1)} cm", dx=-8, dy=-8, anchor="end")
    f.legend(510, 60, [(ORANGE, "B = 6 cm"), (BLUE, "B = 12 cm"), (AQUA, "B = 24 cm")], 24)
    f.text(510, 150, "σ_{Z} = Z² σ_{d} / (f B)", 12, MUTED)
    f.text(510, 175, "Gấp đôi khoảng cách: sai số × 4.", 12, MUTED)
    f.text(510, 193, "Gấp đôi baseline: sai số ÷ 2.", 12, MUTED)
    return f


@figure
def ge_ba_sparsity():
    f = Fig(700, 300, "Ma trận JᵀJ của bundle adjustment: 4 camera, 10 điểm")
    seen = {j: [(j % 4), ((j + 1) % 4)] + ([(j + 2) % 4] if j % 3 == 0 else []) for j in range(10)}
    nc, npt, c = 4, 10, 4
    dims = [6] * nc + [3] * npt
    off = [sum(dims[:i]) for i in range(len(dims))]
    n = sum(dims)
    x0, y0 = 30, 35
    f.rect(x0, y0, n * c, n * c, "#fff", AXIS, 1)
    def blk(i, j, col):
        f.rect(x0 + off[j] * c, y0 + off[i] * c, dims[j] * c - .6, dims[i] * c - .6, col)
    for i in range(nc):
        blk(i, i, BLUE)
    for j in range(npt):
        blk(nc + j, nc + j, AQUA)
        for i in seen[j]:
            blk(i, nc + j, ORANGE)
            blk(nc + j, i, ORANGE)
    f.path([(x0 + 24 * c, y0), (x0 + 24 * c, y0 + n * c)], INK, 1)
    f.path([(x0, y0 + 24 * c), (x0 + n * c, y0 + 24 * c)], INK, 1)
    f.text(x0 + 12 * c, y0 - 8, "camera", 12, anchor="middle")
    f.text(x0 + (24 + 15) * c, y0 - 8, "điểm", 12, anchor="middle")
    tx = 290
    f.rect(tx, 60, 13, 13, BLUE)
    f.text(tx + 20, 71, "U: khối camera (6 × 6), chéo khối", 12)
    f.rect(tx, 86, 13, 13, AQUA)
    f.text(tx + 20, 97, "V: khối điểm (3 × 3), chéo khối", 12)
    f.rect(tx, 112, 13, 13, ORANGE)
    f.text(tx + 20, 123, "W: camera i nhìn thấy điểm j", 12)
    f.text(tx, 160, "Phần bù Schur khử điểm:", 12, bold=True)
    f.text(tx, 182, "(U − W V^{−1} W^{T}) δc = r_{c} − W V^{−1} r_{p}", 12)
    f.text(tx, 204, "V^{−1} rẻ vì chỉ là các khối 3 × 3 rời nhau.", 12, MUTED)
    f.text(tx, 222, "Hệ còn lại chỉ có kích thước 6 × số camera;", 12, MUTED)
    f.text(tx, 240, "sau đó thế ngược để lấy δp của từng điểm.", 12, MUTED)
    return f


# ---------------------------------------------------------------- 09 (mở rộng): UKF và IMU

def ellipse_pts(m, P, k=2.0, n=80):
    a, b, d = P[0][0], P[0][1], P[1][1]
    tr, det = a + d, a * d - b * b
    l1 = tr / 2 + math.sqrt(max(tr * tr / 4 - det, 0))
    l2 = tr / 2 - math.sqrt(max(tr * tr / 4 - det, 0))
    th = .5 * math.atan2(2 * b, a - d)
    out = []
    for t in linspace(0, 2 * PI, n):
        x, y = k * math.sqrt(l1) * math.cos(t), k * math.sqrt(max(l2, 0)) * math.sin(t)
        out.append((m[0] + x * math.cos(th) - y * math.sin(th), m[1] + x * math.sin(th) + y * math.cos(th)))
    return out


def mean_cov(pts, w=None, wc=None):
    n = len(pts)
    w = w or [1 / n] * n
    wc = wc or w
    m = (sum(wi * p[0] for wi, p in zip(w, pts)), sum(wi * p[1] for wi, p in zip(w, pts)))
    P = [[sum(wi * (p[i] - m[i]) * (p[j] - m[j]) for wi, p in zip(wc, pts)) for j in range(2)] for i in range(2)]
    return m, P


@figure
def es_unscented():
    f = Fig(700, 300, "Đổi tọa độ cực sang Descartes: EKF, UKF và Monte Carlo")
    rm, sr, bm, sb = 1.0, .02, PI / 2, math.radians(15)
    g = lambda r, b: (r * math.cos(b), r * math.sin(b))
    rnd = random.Random(7)
    mc = [g(rnd.gauss(rm, sr), rnd.gauss(bm, sb)) for _ in range(700)]
    m_mc, P_mc = mean_cov(mc)
    J = [[math.cos(bm), -rm * math.sin(bm)], [math.sin(bm), rm * math.cos(bm)]]
    S = [[sr * sr, 0], [0, sb * sb]]
    P_ekf = [[sum(J[i][k] * S[k][k] * J[j][k] for k in range(2)) for j in range(2)] for i in range(2)]
    nn, kap = 2, 1.0
    lam = nn + kap - nn
    sq = math.sqrt(nn + lam)
    sig = [(rm, bm), (rm + sq * sr, bm), (rm - sq * sr, bm), (rm, bm + sq * sb), (rm, bm - sq * sb)]
    w = [lam / (nn + lam)] + [1 / (2 * (nn + lam))] * 4
    ys = [g(*s_) for s_ in sig]
    m_ut, P_ut = mean_cov(ys, w)
    a = f.axes(50, 25, 420, 230, (-.75, .75), (.7, 1.08), "", "x", "y", (-.6, -.3, 0, .3, .6), (.7, .8, .9, 1), xfmt=vi, yfmt=vi)
    for x, y in mc:
        if not (-.75 < x < .75 and .7 < y < 1.08):
            continue
        f.circle(*a.p(x, y), 1.3, "#b9bec6", "none", 0)
    a.line(*zip(*ellipse_pts(m_mc, P_mc)), MUTED, 1.8, "5 4")
    a.line(*zip(*ellipse_pts((0, rm), P_ekf)), ORANGE, 2)
    a.line(*zip(*ellipse_pts(m_ut, P_ut)), BLUE, 2)
    a.dots([0], [rm], ORANGE, 4.5)
    a.dots([m_ut[0]], [m_ut[1]], BLUE, 4.5)
    a.dots([p[0] for p in ys], [p[1] for p in ys], AQUA, 3.5)
    f.legend(490, 60, [(MUTED, "Monte Carlo (700 mẫu)"), (ORANGE, "EKF: tuyến tính hóa"), (BLUE, "UKF: 5 điểm sigma")], 24)
    f.text(490, 150, f"Trung bình y: MC {vi(m_mc[1], 3)}, UKF {vi(m_ut[1], 3)},", 12, MUTED)
    f.text(490, 168, "EKF 1,000.", 12, MUTED)
    f.text(490, 195, "r ~ N(1; 0,02²), β ~ N(90°; 15°²)", 12, MUTED)
    f.text(490, 213, "Elip 2σ.", 12, MUTED)
    return f


@figure
def es_allan():
    f = Fig(720, 300, "Đường lệch Allan (mô hình) của một con quay MEMS")
    N, B, K = .005, .0014, 2e-5
    flat = math.sqrt(2 * math.log(2) / PI) * B
    sig = lambda t: math.sqrt(N * N / t + flat * flat + K * K * t / 3)
    lg = math.log10
    sup = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")
    a = f.axes(70, 25, 430, 220, (.01, 1e4), (-3.3, -1.1), "", "τ (s)", "σ(τ) (°/s)", (.01, .1, 1, 10, 100, 1000, 10000), (-3, -2),
               logx=True, xfmt=lambda v: f"{v:g}".replace(".", ","), yfmt=lambda v: "10" + str(int(v)).translate(sup))
    a.fn(lambda t: lg(N / math.sqrt(t)), AXIS, 300, 1.3, "5 4")
    a.fn(lambda t: lg(K * math.sqrt(t / 3)), AXIS, 300, 1.3, "5 4")
    a.fn(lambda t: lg(flat), AXIS, 300, 1.3, "5 4")
    a.fn(lambda t: lg(sig(t)), BLUE, 400, 2.4)
    a.dots([1, 3], [lg(N), lg(K)], INK)
    a.text(1, lg(N), "N tại τ = 1 s", dx=8, dy=-6)
    a.text(3, lg(K), "K tại τ = 3 s", dx=8, dy=14)
    tmin = min(logspace(-2, 4, 600), key=sig)
    a.dots([tmin], [lg(sig(tmin))], ORANGE)
    a.text(tmin, lg(sig(tmin)), "đáy ≈ 0,664 B", anchor="middle", dy=-12)
    a.text(.02, lg(N / math.sqrt(.02)), "dốc −½", dx=8, dy=16)
    a.text(9000, lg(sig(9000)), "dốc +½", anchor="end", dx=-4, dy=-14)
    f.text(520, 60, f"N = {vi(N)} °/s/√Hz", 12)
    f.text(520, 78, "(ARW 0,3 °/√h)", 12, MUTED)
    f.text(520, 103, f"B = {vi(B)} °/s (≈ 5 °/h)", 12)
    f.text(520, 128, "K = 2·10⁻⁵ °/s/√s", 12)
    f.text(520, 165, "N → nhiễu trắng σ_{g} trong Q", 12, MUTED)
    f.text(520, 183, "K → bước ngẫu nhiên σ_{bg} của bias", 12, MUTED)
    f.text(520, 201, "B → độ ổn định bias, để so sánh", 12, MUTED)
    f.text(520, 219, "giữa các IMU", 12, MUTED)
    return f


# ---------------------------------------------------------------- 10 (mở rộng): huấn luyện và phát hiện

@figure
def ml_lr_schedule():
    f = Fig(700, 270, "Lịch learning rate trong 100 nghìn bước")
    peak, wu, T = 1.0, 5, 100
    cos = lambda t: peak * t / wu if t < wu else peak * .5 * (1 + math.cos(PI * (t - wu) / (T - wu)))
    step = lambda t: peak if t < 60 else peak * .1 if t < 85 else peak * .01
    a = f.axes(70, 25, 420, 200, (0, 100), (0, 1.1), "", "bước (nghìn)", "LR / LR đỉnh", range(0, 101, 20), (0, .25, .5, .75, 1), yfmt=vi)
    a.fn(cos, BLUE, 500)
    xs = linspace(0, 100, 1001)
    a.line(xs, [step(t) for t in xs], ORANGE, 2)
    a.vline(wu, MUTED)
    a.text(wu, 1.02, "hết warmup", 11, MUTED, dx=6)
    f.legend(510, 60, [(BLUE, "warmup + cosine"), (ORANGE, "giảm theo bậc (×0,1)")], 24)
    f.text(510, 125, "Warmup tuyến tính 5k bước,", 12, MUTED)
    f.text(510, 143, "rồi LR = ½ LR_{đỉnh}(1 + cos(πt'/T')).", 12, MUTED)
    f.text(510, 170, "Bậc: giảm 10 lần ở 60k và 85k.", 12, MUTED)
    return f


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    area = lambda r: (r[2] - r[0]) * (r[3] - r[1])
    return inter / (area(a) + area(b) - inter)


@figure
def ml_nms():
    f = Fig(720, 260, "NMS với ngưỡng IoU 0,5")
    boxes = [((40, 30, 130, 160), .92), ((52, 42, 140, 168), .81), ((32, 20, 118, 150), .60), ((122, 35, 212, 165), .88), ((132, 47, 218, 172), .55)]
    order = sorted(range(len(boxes)), key=lambda i: -boxes[i][1])
    keep, drop = [], {}
    while order:
        i = order.pop(0)
        keep.append(i)
        rest = []
        for j in order:
            v = iou(boxes[i][0], boxes[j][0])
            if v > .5:
                drop[j] = (i, v)
            else:
                rest.append(j)
        order = rest
    cols = [BLUE, BLUE, BLUE, ORANGE, ORANGE]
    for k, title in enumerate(("Trước NMS: 5 hộp", f"Sau NMS: giữ {len(keep)} hộp")):
        ox = 20 + 360 * k
        f.text(ox + 125, 22, title, 13, anchor="middle", bold=True)
        f.rect(ox, 10 + 20, 250, 190, GRAY_L, "none", 0, 4)
        spots = ["tl", "br", "above", "tr", "below"]
        for i, (b, sc) in enumerate(boxes):
            if k == 1 and i not in keep:
                continue
            x1, y1, x2, y2 = ox + b[0] - 20, b[1] + 15, ox + b[2] - 20, b[3] + 15
            f.rect(x1, y1, x2 - x1, y2 - y1, "none", cols[i], 2 if k else 1.4)
            pos = {"tl": (x1 + 4, y1 + 14, "start"), "br": (x2 - 4, y2 - 5, "end"), "above": (x1, y1 - 4, "start"),
                   "tr": (x2 - 4, y1 + 14, "end"), "below": (x2, y2 + 13, "end")}[spots[i] if k == 0 else "tl"]
            f.text(pos[0], pos[1], vi(sc, 2), 11, cols[i], pos[2], bold=True)
    y = 240
    txt = "; ".join(f"{vi(boxes[j][1], 2)} bị bỏ (IoU {vi(v, 2)} với {vi(boxes[i][1], 2)})" for j, (i, v) in sorted(drop.items()))
    f.text(360, y, txt, 11.5, MUTED, "middle")
    return f


# ---------------------------------------------------------------- 18 CAN bus

def can_wave(bits, lo, hi, x0=0.0):
    """Dạng sóng NRZ: bit 0 (dominant) ở mức lo, bit 1 ở mức hi, mỗi bit rộng 1."""
    xs, ys = [], []
    for i, b in enumerate(bits):
        v = hi if b else lo
        xs += [x0 + i, x0 + i + 1]
        ys += [v, v]
    return xs, ys


@figure
def can_levels():
    f = Fig(740, 300, "Tín hiệu vi sai: nhiễu đồng pha bị triệt khi lấy hiệu")
    bits = [1, 1, 0, 1, 0, 0, 1, 0, 1, 1]
    noise = lambda t: .55 * math.sin(2 * PI * t / 3.1) + .25 * math.sin(2 * PI * t / .7)
    a = f.axes(50, 40, 310, 200, (0, 10), (0, 5), "CAN_H và CAN_L, có nhiễu 0,8 V", "thời gian (bit)", "V", range(0, 11, 2), range(6))
    ts = linspace(0, 10, 600)
    lvl = lambda t, d, r: d if bits[min(int(t), 9)] == 0 else r
    a.line(ts, [lvl(t, 3.5, 2.5) + noise(t) for t in ts], BLUE, 2)
    a.line(ts, [lvl(t, 1.5, 2.5) + noise(t) for t in ts], ORANGE, 2)
    for i, b in enumerate(bits):
        a.text(i + .5, 4.6, str(b), 11, MUTED if b else INK, "middle", bold=not b)
    f.legend(90, 292, [(BLUE, "CAN_H")])
    f.legend(220, 292, [(ORANGE, "CAN_L")])
    b = f.axes(440, 40, 280, 200, (0, 10), (-.5, 3), "Bộ thu đọc V_{diff} = CAN_H − CAN_L", "thời gian (bit)", "V", range(0, 11, 2), (0, .5, .9, 2, 3), yfmt=vi)
    b.line([0, 10, 10, 0], [.5, .5, .9, .9], "none", 0, fill=ORANGE_L, close=True, opacity=.6)
    b.text(.15, .7, "không xác định", 10, MUTED, dy=4)
    xs, ys = can_wave(bits, 2, 0)
    b.line(xs, ys, INK, 2.2)
    b.hline(.9, ORANGE)
    b.hline(.5, AQUA)
    b.text(10, .9, "> 0,9 V: dominant (0)", 11, ORANGE, "end", dy=-5)
    b.text(10, .5, "< 0,5 V: recessive (1)", 11, AQUA, "end", dy=14)
    return f


@figure
def can_arbitration():
    ids = [(0x241, BLUE), (0x245, ORANGE), (0x24A, AQUA)]
    names = ["SOF"] + [f"ID{k}" for k in range(10, -1, -1)] + ["RTR"]
    f = Fig(760, 360, "Phân xử: vừa phát vừa đọc lại, phát 1 mà thấy 0 thì rút lui")
    x0, cw, rh = 120, 47, 62
    for j, n in enumerate(names):
        f.text(x0 + (j + .5) * cw, 42, n, 11, MUTED, "middle")
        f.path([(x0 + j * cw, 50), (x0 + j * cw, 40 + 4 * rh)], GRID, 1)
    seqs = [[0] + [(i >> k) & 1 for k in range(10, -1, -1)] + [0] for i, _ in ids]
    alive, bus = set(range(len(ids))), []
    for j in range(len(names)):
        bus.append(min(seqs[r][j] for r in alive))
        alive = {r for r in alive if seqs[r][j] == bus[j]}
    rows = [(f"Nút 0x{i:03X}", c, s) for (i, c), s in zip(ids, seqs)] + [("Bus", INK, bus)]
    for r, (label, c, seq) in enumerate(rows):
        yhi, ylo = 62 + r * rh, 62 + r * rh + 26
        f.text(x0 - 10, (yhi + ylo) / 2 + 4, label, 12, c, "end", bold=True)
        lost = next((j for j in range(len(seq)) if seq[j] != bus[j]), None) if r < 3 else None
        pts = []
        for j, b in enumerate(seq):
            if lost is not None and j > lost:
                break
            y = yhi if b else ylo
            pts += [(x0 + j * cw, y), (x0 + (j + 1) * cw, y)]
        f.path(pts, c, 2.4)
        for j, b in enumerate(seq):
            if lost is not None and j > lost:
                break
            f.text(x0 + (j + .5) * cw, yhi - 5, str(b), 10, MUTED, "middle")
        if lost is not None:
            xe = x0 + (lost + 1) * cw
            f.path([(xe, ylo), (x0 + len(seq) * cw, ylo)], c, 1.4, "4 4")
            f.rect(x0 + lost * cw + 2, yhi - 2, cw - 4, ylo - yhi + 4, "none", RED, 1.6, 4)
            f.text(x0 + len(seq) * cw, ylo + 17, f"thua ở {names[lost]}: phát 1, đọc 0 → chỉ nhận", 11, c, "end")
    f.text(x0, 328, "0x241 = 010 0100 0001, 0x245 = 010 0100 0101, 0x24A = 010 0100 1010 (bit cao nhất phát trước).", 12, MUTED)
    f.text(x0, 346, "Bus là AND của mọi nút: một bit 0 (dominant) là đủ. ID nhỏ nhất thắng mà khung không bị hỏng.", 12, MUTED)
    return f


@figure
def can_frame():
    fields = [("SOF", 1, BLUE_L), ("ID", 11, BLUE_L), ("RTR", 1, BLUE_L), ("IDE", 1, YELLOW), ("r0", 1, YELLOW),
              ("DLC", 4, YELLOW), ("Dữ liệu 0–8 byte", 16, AQUA_L), ("CRC", 15, ORANGE_L), ("del", 1, ORANGE_L),
              ("ACK", 1, "#e8d8f5"), ("del", 1, "#e8d8f5"), ("EOF", 7, GRAY_L), ("IFS", 3, GRAY_L)]
    f = Fig(760, 250, "Khung dữ liệu chuẩn (ví dụ 2 byte dữ liệu: 63 bit chưa kể bit nhồi)")
    k, x, y, h = 11.2, 24, 80, 44
    groups = [("Phân xử", 0, 3), ("Điều khiển", 3, 6), ("Dữ liệu", 6, 7), ("CRC", 7, 9), ("ACK", 9, 11), ("Kết thúc", 11, 13)]
    xs = [x]
    for _, n, _ in fields:
        xs.append(xs[-1] + n * k)
    for i, (name, n, col) in enumerate(fields):
        w = n * k
        f.rect(xs[i], y, w, h, col, INK, 1)
        if w >= 40:
            f.text(xs[i] + w / 2, y + 20, name, 12, anchor="middle", halo=False)
            f.text(xs[i] + w / 2, y + 36, f"{n} bit", 10, MUTED, "middle", halo=False)
        else:
            f.text(xs[i] + w / 2, y + h + 14 + (i % 2) * 14, name, 10, INK, "middle")
            f.text(xs[i] + w / 2, y + 28, str(n), 10, MUTED, "middle", halo=False)
    for name, a, b in groups:
        xa, xb = xs[a] + 1, xs[b] - 1
        f.path([(xa, y - 8), (xa, y - 14), (xb, y - 14), (xb, y - 8)], MUTED, 1.2)
        f.text((xa + xb) / 2, y - 20, name, 12, MUTED, "middle", bold=True)
    f.path([(xs[0], y + h + 46), (xs[8] - 1, y + h + 46)], BLUE, 2)
    f.text((xs[0] + xs[8]) / 2, y + h + 62, "vùng có nhồi bit: sau 5 bit giống nhau chèn 1 bit ngược", 12, BLUE, "middle")
    f.text(24, 238, "Bên phát để ACK recessive; mọi nút nhận đúng (kể cả nút lọc bỏ ID) ghi đè thành dominant.", 12, MUTED)
    return f


@figure
def can_bittiming():
    segs = [("SYNC", 1, GRAY_L), ("PROP", 6, BLUE_L), ("PHASE1", 6, AQUA_L), ("PHASE2", 3, ORANGE_L)]
    f = Fig(740, 270, "Một bit = 16 time quantum; điểm lấy mẫu ở 13/16 = 81,25%")
    x0, k, y = 60, 38, 120
    x = x0
    for name, n, col in segs:
        for i in range(n):
            f.rect(x + i * k, y, k, 34, col, INK, .8)
        f.text(x + n * k / 2, y + 22, name if n > 1 else "S", 12, anchor="middle", bold=True, halo=False)
        f.text(x + n * k / 2, y + 52, f"{n} t_{{q}}", 11, MUTED, "middle")
        x += n * k
    sp = x0 + 13 * k
    f.arrow(sp, y - 46, sp, y - 2, RED, 2.2)
    f.text(sp, y - 52, "điểm lấy mẫu", 12, RED, "middle", bold=True)
    f.path([(x0 - 40, 70), (x0, 70), (x0 + 6, 52), (x0 + 16 * k - 6, 52), (x0 + 16 * k, 70), (x0 + 16 * k + 40, 70)], INK, 2)
    f.text(x0 + 4, 46, "cạnh mong đợi trong SYNC", 11, MUTED)
    f.path([(sp - 2 * k, y + 70), (sp, y + 70)], AQUA, 3)
    f.path([(x0 + 16 * k - 2 * k, y + 88), (x0 + 16 * k, y + 88)], ORANGE, 3)
    f.text(sp - 2 * k - 8, y + 74, "cạnh đến muộn: kéo dài PHASE1 tối đa SJW", 11, AQUA, "end")
    f.text(x0 + 14 * k - 8, y + 92, "cạnh đến sớm: rút ngắn PHASE2 tối đa SJW", 11, ORANGE, "end")
    f.text(x0, 258, "Ví dụ: f_{CAN} = 16 MHz, BRP = 2 → t_{q} = 125 ns, bit = 2 µs → 500 kbit/s. PROP bù trễ khứ hồi khi phân xử.", 12, MUTED)
    return f


@figure
def can_errors():
    f = Fig(720, 280, "Cô lập lỗi: mỗi nút tự rút lui khi bộ đếm lỗi tăng")
    pos = {"A": (120, 130), "P": (360, 130), "B": (600, 130)}
    f.box(*pos["A"], 170, 66, "Error Active|cờ lỗi 6 bit dominant", AQUA_L, AQUA)
    f.box(*pos["P"], 170, 66, "Error Passive|cờ lỗi 6 bit recessive", YELLOW + "40", YELLOW)
    f.box(*pos["B"], 170, 66, "Bus Off|không phát, không ACK", ORANGE_L, RED)
    f.arrow(205, 115, 275, 115, INK, 1.8)
    f.text(240, 88, "TEC > 127 hoặc REC > 127", 11, anchor="middle")
    f.arrow(275, 145, 205, 145, INK, 1.8)
    f.text(240, 180, "TEC ≤ 127 và REC ≤ 127", 11, anchor="middle")
    f.arrow(445, 130, 515, 130, INK, 1.8)
    f.text(480, 120, "TEC > 255", 11, anchor="middle")
    f.path([(600, 163), (600, 222), (60, 222)], INK, 1.8)
    f.arrow(60, 222, 60, 165, INK, 1.8)
    f.text(360, 215, "128 lần 11 bit recessive (và phần mềm cho phép) → TEC = REC = 0", 11, anchor="middle")
    f.arrow(120, 60, 120, 96, INK, 1.4)
    f.text(130, 70, "khởi động", 11, MUTED)
    f.text(20, 250, "Bên phát lỗi: TEC + 8; phát tốt: TEC − 1. Bên nhận lỗi: REC + 1; nhận tốt: REC − 1.", 12, MUTED)
    f.text(20, 270, "Một board không ai ACK: TEC dừng ở 128 (Error Passive), không bao giờ Bus Off, phát lại mãi.", 12, MUTED)
    return f


def can_frame_time(n, rn, rd=None, worst=True):
    """Thời gian khung (s), ID chuẩn, gồm IFS. rd=None: Classical CAN."""
    if rd is None:
        bits = 8 * n + 47 + ((8 * n + 33) // 4 if worst else 0)
        return bits / rn
    nom, dat = 29, 1 + 4 + 8 * n + 4 + (17 if n <= 16 else 21) + (6 if n <= 16 else 7) + 1
    if worst:
        s = (17 + 5 + 8 * n - 1) // 4
        nom, dat = nom + 4, dat + s - 4
    return nom / rn + dat / rd


@figure
def can_fd_throughput():
    f = Fig(720, 300, "Thông lượng dữ liệu theo payload (ID chuẩn, nhồi bit xấu nhất)")
    sizes = [1, 2, 4, 8, 12, 16, 20, 24, 32, 48, 64]
    a = f.axes(60, 30, 420, 220, (0, 64), (0, 4), "", "byte dữ liệu mỗi khung", "Mbit/s dữ liệu", (0, 8, 16, 24, 32, 48, 64), range(5))
    series = [(None, 500e3, None, MUTED, "Classical 500 kbit/s"), (None, 1e6, None, INK, "Classical 1 Mbit/s"),
              (None, 500e3, 2e6, BLUE, "FD 500 k + 2 Mbit/s"), (None, 1e6, 5e6, ORANGE, "FD 1 M + 5 Mbit/s")]
    for _, rn, rd, c, _ in series:
        xs = [n for n in sizes if rd or n <= 8]
        ys = [8 * n / can_frame_time(n, rn, rd) / 1e6 for n in xs]
        a.line(xs, ys, c, 2.2)
        a.dots(xs, ys, c, 3)
    f.legend(500, 60, [(c, lab) for *_, c, lab in series], 22)
    t = can_frame_time(64, 1e6, 5e6)
    f.text(500, 170, f"FD 64 byte, 1 M + 5 M: {vi(t * 1e6, 0)} µs/khung,", 12, MUTED)
    f.text(500, 188, f"{vi(8 * 64 / t / 1e6, 2)} Mbit/s dữ liệu.", 12, MUTED)
    f.text(500, 212, "Pha phân xử và ACK vẫn ở tốc độ", 12, MUTED)
    f.text(500, 230, "nominal: payload lớn mới tận dụng", 12, MUTED)
    f.text(500, 248, "được pha dữ liệu nhanh.", 12, MUTED)
    return f


@figure
def canopen_nmt():
    f = Fig(720, 330, "NMT: trạng thái của một nút CANopen")
    f.box(360, 55, 230, 50, "Initialisation|gửi boot-up 0x700+ID [00]", GRAY_L, MUTED)
    f.box(150, 170, 200, 62, "Pre-operational|SDO, NMT, heartbeat", YELLOW + "40", YELLOW)
    f.box(570, 170, 200, 62, "Operational|SDO, PDO, SYNC, EMCY", AQUA_L, AQUA)
    f.box(360, 260, 200, 44, "Stopped|chỉ NMT, heartbeat", ORANGE_L, RED, 12)
    f.arrow(300, 80, 190, 138, INK, 1.6)
    f.text(190, 100, "tự động", 11, MUTED)
    f.arrow(250, 158, 470, 158, INK, 1.6)
    f.text(360, 150, "0x01 Start", 11, anchor="middle")
    f.arrow(470, 184, 250, 184, INK, 1.6)
    f.text(360, 200, "0x80 Pre-operational", 11, anchor="middle")
    f.arrow(130, 203, 290, 252, INK, 1.4)
    f.arrow(590, 203, 430, 252, INK, 1.4)
    f.text(190, 245, "0x02 Stop", 11, MUTED)
    f.text(520, 245, "0x02 Stop", 11, MUTED)
    f.text(20, 320, "0x81 Reset node và 0x82 Reset communication đưa nút về Initialisation từ mọi trạng thái.", 11, MUTED)
    return f


@figure
def canopen_sdo_block():
    f = Fig(720, 330, "SDO block download: ví dụ node 5 ghi 0x1F50:1")
    f.text(130, 40, "Client (master)", 13, bold=True, anchor="middle")
    f.text(590, 40, "Server (node 5)", 13, bold=True, anchor="middle")
    f.path([(130, 52), (130, 318)], MUTED, 1.4)
    f.path([(590, 52), (590, 318)], MUTED, 1.4)
    rows = [(75, True, "0x605  C6 50 1F 01 <kích thước>", "khởi đầu, hỗ trợ CRC"),
            (110, False, "0x585  A4 50 1F 01 <blksize>", "chấp nhận, blksize ≤ 127"),
            (150, True, "0x605  seq 1 … blksize (7 byte mỗi đoạn)", "không ACK từng đoạn"),
            (190, False, "0x585  A2 <ackseq> <blksize mới>", "ACK một lần cho cả block"),
            (230, True, "0x605  C1 | n<<2  <CRC-16>", "kết thúc, n = byte đệm"),
            (270, False, "0x585  A1", "xác nhận kết thúc")]
    for y, right, label, note in rows:
        if right:
            f.arrow(135, y, 585, y, BLUE, 1.8)
        else:
            f.arrow(585, y, 135, y, ORANGE, 1.8)
        f.text(360, y - 7, label, 11, anchor="middle")
        f.text(360, y + 14, note, 10, MUTED, anchor="middle")
    f.text(20, 312, "Mất đoạn: ackseq nhỏ hơn số đã gửi; client gửi lại từ đoạn ackseq + 1 trong block kế tiếp.", 11, MUTED)
    return f


@figure
def canopen_busload():
    f = Fig(720, 300, "Tải bus của PDO hai chiều 8 byte mỗi chu kỳ SYNC (1 Mbit/s, không nhồi bit)")
    a = f.axes(60, 30, 420, 220, (1, 10), (0, 200), "", "chu kỳ SYNC (ms)", "tải bus (%)", (1, 2, 3, 5, 7, 10), (0, 50, 100, 150, 200))
    for nodes, c in ((4, BLUE), (8, ORANGE), (16, RED)):
        bits = 47 + nodes * 2 * 111
        a.fn(lambda t, b=bits: b / 1e6 / (t * 1e-3) * 100, c, 200, 2.2)
    a.hline(50, MUTED)
    a.hline(100, RED)
    f.legend(500, 60, [(BLUE, "4 nút"), (ORANGE, "8 nút"), (RED, "16 nút")], 22)
    f.text(500, 150, "Khung 8 byte: 111 bit; SYNC: 47 bit.", 12, MUTED)
    f.text(500, 168, "8 nút: 1823 bit mỗi chu kỳ,", 12, MUTED)
    f.text(500, 186, "5 ms → 36,5%; 1 ms → 182%.", 12, MUTED)
    f.text(500, 210, "Đường xám: mục tiêu 50%.", 12, MUTED)
    return f


# ---------------------------------------------------------------- 01–03 (mở rộng)

@figure
def la_quadratic():
    f = Fig(740, 270, "Dấu trị riêng quyết định hình dạng của dạng toàn phương")
    titles = ("Xác định dương: λ = 3; 1", "Nửa xác định: λ = 2; 0", "Không xác định: λ = 1; −1")
    forms = (lambda x, y: 2 * x * x + 2 * x * y + 2 * y * y, lambda x, y: (x + y) ** 2, lambda x, y: 2 * x * y)
    notes = ("cực tiểu duy nhất", "máng: cả một đường cực tiểu", "điểm yên ngựa")
    for i, (title, g, note) in enumerate(zip(titles, forms, notes)):
        a = f.axes(35 + 240 * i, 35, 190, 180, (-2, 2), (-1.9, 1.9), title, "", "", (-1, 0, 1), (-1, 0, 1), grid=False)
        a.contour(g, (.5, 1.5, 3, 5, 8), BLUE)
        if i == 2:
            a.contour(g, (-.5, -1.5, -3, -5), ORANGE)
        if i == 1:
            a.line([-2, 2], [2, -2], INK, 2)
        else:
            a.dots([0], [0], INK)
        f.text(130 + 240 * i, 250, note, 12, MUTED, "middle")
    return f


@figure
def la_pca():
    f = Fig(700, 320, "PCA và hồi quy trên cùng năm điểm")
    pts = [(1, 1), (2, 3), (3, 2), (4, 5), (5, 4)]
    a = f.axes(50, 25, 290, 245, (0, 6.5), (0, 5.5), "", "x", "y", range(7), range(6))
    a.line([0, 5.5], [0, 5.5], BLUE, 2.4)
    a.line([0, 6.5], [.6, 5.8], ORANGE, 2, "6 4")
    for x, y in pts:
        m = (x + y) / 2
        a.line([x, m], [y, m], BLUE, 1.2, "3 3")
    r = 1 / math.sqrt(2)
    a.arrow(3, 3, 3 + r * math.sqrt(4.5), 3 + r * math.sqrt(4.5), INK, 2.6)
    a.arrow(3, 3, 3 - r * math.sqrt(.5), 3 + r * math.sqrt(.5), INK, 2.6)
    a.dots([q[0] for q in pts], [q[1] for q in pts], AQUA, 5)
    f.legend(365, 60, [(BLUE, "trục PCA thứ nhất, độ dốc 1"), (ORANGE, "hồi quy y theo x, độ dốc 0,8")], 24)
    f.text(365, 125, "Mũi tên: √λ_{1} = 2,12 và √λ_{2} = 0,71", 12)
    f.text(365, 150, "Nét đứt xanh: khoảng cách vuông góc mà", 12, MUTED)
    f.text(365, 168, "PCA tối thiểu.", 12, MUTED)
    f.text(365, 193, "Trục 1 giữ 4,5/5 = 90% phương sai.", 12, MUTED)
    return f


@figure
def la_conditioning():
    f = Fig(720, 290, "Số điều kiện: nhiễu nhỏ ở vế phải, nghiệm đổi nhiều hay ít")
    for i, (m, title) in enumerate(((1.0, "Hai đường vuông góc: κ = 1"), (-.8, "Hai đường gần song song"))):
        a = f.axes(45 + 350 * i, 35, 259, 190, (0, 3), (0, 2.2), title, "x", "y", range(4), range(3))
        l1 = lambda x: 2 - x
        a.fn(l1, BLUE)
        for d, c in ((0, ORANGE), (.15, RED)):
            g = lambda x, d=d: 1 + m * (x - 1) + d
            a.fn(g, c, dash="" if d == 0 else "5 4")
            x = (1 + m - d) / (m + 1)
            a.dots([x], [l1(x)], c, 5)
    f.text(360, 282, "Nét đứt đỏ: đường cam dịch lên 0,15. Giao điểm dịch 0,11 ở hình trái và 1,06 ở hình phải.", 12, MUTED, "middle")
    return f


@figure
def ca_lagrange():
    f = Fig(660, 310, "Nhân tử Lagrange: đường mức tiếp xúc với ràng buộc")
    a = f.axes(50, 25, 340, 238, (-1, 4), (-.5, 3), "", "x", "y", range(-1, 5), range(4), grid=False)
    a.contour(lambda x, y: x * x + y * y, (1, 2.5, 7.5, 10), "#c9ced6")
    a.contour(lambda x, y: x * x + y * y, (5,), BLUE, w=2.4)
    a.line([-1, 4], [3, .5], ORANGE, 2.4)
    a.arrow(1, 2, 1.4, 2.8, INK, 2.4)
    a.dots([1], [2], RED, 5.5)
    a.text(1, 2, "(1; 2)", 12, dx=-10, dy=16, anchor="end")
    a.text(1.4, 2.8, "∇f ∥ ∇g", 12, dx=8, dy=6)
    f.legend(410, 70, [("#c9ced6", "các đường mức của x² + y²"), (BLUE, "đường mức tối ưu, f = 5"), (ORANGE, "ràng buộc x + 2y = 5")], 24)
    f.text(410, 160, "Nếu hai đường cắt nhau, đi dọc ràng", 12, MUTED)
    f.text(410, 178, "buộc vẫn giảm được f. Chỉ khi tiếp", 12, MUTED)
    f.text(410, 196, "xúc mới không giảm được nữa.", 12, MUTED)
    return f


@figure
def ca_backprop():
    f = Fig(760, 240, "Lan truyền ngược qua đồ thị tính toán")
    w, x, b, t = .5, 2, -.5, 1
    z = w * x + b
    y = 1 / (1 + math.exp(-z))
    L = (y - t) ** 2 / 2
    dy = y - t
    dz = dy * y * (1 - y)
    nodes = ((60, 40, "w"), (60, 170, "b"), (270, 105, "z = wx + b"), (470, 105, "y = σ(z)"), (670, 105, "L = ½(y − t)²"))
    for (x1, y1), (x2, y2), fwd, bwd in (
            ((95, 46), (207, 90), f"{vi(w)}", f"{vi(dz * x, 3)}"), ((95, 164), (207, 120), f"{vi(b)}", f"{vi(dz, 4)}"),
            ((333, 105), (415, 105), f"{vi(z)}", f"{vi(dz, 4)}"), ((525, 105), (607, 105), f"{vi(y, 3)}", f"{vi(dy, 3)}")):
        f.arrow(x1, y1, x2, y2, INK, 1.8)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        off = 14 if y1 != y2 else 10
        f.text(mx, my - off, fwd, 13, BLUE, "middle", bold=True)
        f.text(mx, my + off + 11, bwd, 13, ORANGE, "middle", bold=True)
    for i, (px, py, lab) in enumerate(nodes):
        f.box(px, py, 66 if i < 2 else 120 if i != 3 else 106, 40, lab)
    f.text(670, 147, f"L = {vi(L, 4)}", 13, BLUE, "middle", bold=True)
    f.legend(60, 226, [(BLUE, "giá trị khi đi tiến")])
    f.legend(260, 226, [(ORANGE, "đạo hàm ∂L/∂(·) khi đi ngược")])
    f.text(740, 226, "x = 2; t = 1", 12, MUTED, "end")
    return f


@figure
def ca_ode():
    f = Fig(740, 290, "Giải số phương trình vi phân")
    a = f.axes(50, 35, 290, 195, (0, 4), (0, 1.05), "ẋ = −x, bước h = 1", "t", "x", range(5), (0, .5, 1), yfmt=vi)
    a.fn(lambda t: math.exp(-t), INK, w=2.6)
    h = 1.0
    rk = 1 - h + h ** 2 / 2 - h ** 3 / 6 + h ** 4 / 24
    for g, c in ((1 / (1 + h), ORANGE), (rk, AQUA), (1 - h, BLUE)):
        ys = [g ** k for k in range(5)]
        a.line(range(5), ys, c, 1.6, "4 3")
        a.dots(range(5), ys, c)
    f.legend(170, 62, [(INK, "nghiệm đúng"), (BLUE, "Euler tiến"), (ORANGE, "Euler lùi"), (AQUA, "RK4")], 18)
    a = f.axes(420, 35, 290, 195, (0, .4), (-12, 12), "ẋ = −50x, bước h = 0,05", "t", "x", (0, .1, .2, .3, .4), (-10, 0, 10), xfmt=vi)
    a.fn(lambda t: math.exp(-50 * t), INK, w=2.6)
    ts = [.05 * k for k in range(7)]
    a.line(ts, [(-1.5) ** k for k in range(7)], BLUE, 1.6, "4 3")
    a.dots(ts, [(-1.5) ** k for k in range(7)], BLUE)
    ts = [.05 * k for k in range(9)]
    a.dots(ts, [(1 / 3.5) ** k for k in range(9)], ORANGE, 3.4)
    f.text(395, 282, "Hình phải: hệ cứng. Euler tiến mất ổn định vì hλ = 2,5 > 2; Euler lùi vẫn bám nghiệm.", 12, MUTED, "middle")
    return f


@figure
def ca_fd_error():
    f = Fig(700, 300, "Sai số đạo hàm số của sin x tại x = 1")
    a = f.axes(70, 25, 400, 215, (1e-13, 1), (-12, 0), "", "bước h", "sai số tuyệt đối", (1e-12, 1e-9, 1e-6, 1e-3, 1),
               range(-12, 1, 3), logx=True, xfmt=lambda v: f"10^{{{round(math.log10(v))}}}".replace("-", "−"),
               yfmt=lambda v: f"10^{{{v}}}".replace("-", "−"))
    hs = [10 ** (-13 + 13 * k / 90) for k in range(91)]
    fw = lambda h: (math.sin(1 + h) - math.sin(1)) / h
    ce = lambda h: (math.sin(1 + h) - math.sin(1 - h)) / (2 * h)
    for g, c in ((fw, BLUE), (ce, ORANGE)):
        a.line(hs, [math.log10(max(abs(g(h) - math.cos(1)), 1e-13)) for h in hs], c, 1.8)
    f.legend(490, 60, [(BLUE, "sai phân tiến"), (ORANGE, "sai phân trung tâm")], 24)
    f.text(490, 125, "Bước tốt nhất:", 12, bold=True)
    f.text(490, 145, "tiến ≈ 10^{−8}", 12)
    f.text(490, 163, "trung tâm ≈ 10^{−5}", 12)
    f.text(490, 190, "Trái: làm tròn, ~ε/h.", 12, MUTED)
    f.text(490, 208, "Phải: cắt cụt, ~h hoặc h².", 12, MUTED)
    return f


@figure
def st_beta():
    f = Fig(680, 280, "Cập nhật Beta–nhị thức")
    a = f.axes(50, 25, 430, 200, (0, 1), (0, 10), "", "độ chính xác p", "mật độ", (0, .2, .4, .6, .8, 1), range(0, 11, 2), xfmt=vi)

    def beta(x, p, q):
        if not 0 < x < 1:
            return 1.0 if p == q == 1 else 0.0
        return math.exp(math.lgamma(p + q) - math.lgamma(p) - math.lgamma(q) + (p - 1) * math.log(x) + (q - 1) * math.log(1 - x))
    items = (((1, 1), MUTED, "chưa có dữ liệu: Beta(1, 1)"), ((10, 2), BLUE, "9/10 đúng: Beta(10, 2)"), ((46, 6), ORANGE, "45/50 đúng: Beta(46, 6)"))
    for (p, q), c, _ in items:
        a.fn(lambda x: beta(x, p, q), c, n=400)
    f.legend(495, 70, [(c, lab) for _, c, lab in items], 26)
    f.text(495, 160, "Cùng tỉ lệ 90% đúng,", 12, MUTED)
    f.text(495, 178, "nhiều mẫu hơn thì hẹp hơn.", 12, MUTED)
    return f


@figure
def st_clt():
    f = Fig(740, 275, "Trung bình của n mẫu phân phối mũ, λ = 1")
    for i, n in enumerate((1, 5, 30)):
        hi = 4 if n == 1 else 2.5
        top = {1: 1.1, 5: 1.1, 30: 2.5}[n]
        a = f.axes(40 + 240 * i, 35, 200, 170, (0, hi), (0, top), f"n = {n}", "trung bình mẫu", "", (0, 1, 2, 3, 4) if n == 1 else (0, 1, 2), ())
        # Trung bình n biến mũ có phân phối Gamma(n, 1/n)
        g = lambda x, n=n: 0 if x < 0 else math.exp(n * math.log(n) + ((n - 1) * math.log(x) if x > 0 else (0 if n == 1 else -1e3)) - n * x - math.lgamma(n))
        a.area(g, 0, hi)
        a.fn(g, BLUE)
        a.fn(lambda x, n=n: gauss(x, 1, 1 / math.sqrt(n)), ORANGE, dash="5 4", w=1.8)
    f.legend(190, 267, [(BLUE, "phân phối đúng")])
    f.legend(370, 267, [(ORANGE, "xấp xỉ N(1, 1/n)")])
    return f


@figure
def st_ci():
    f = Fig(740, 265, "40 khoảng tin cậy 95% cho kỳ vọng, n = 25")
    rnd = random.Random(4)
    a = f.axes(50, 30, 660, 165, (0, 41), (-1.1, 1.1), "", "thí nghiệm thứ", "", (1, 10, 20, 30, 40), (-1, 0, 1))
    miss = 0
    for k in range(1, 41):
        xs = [rnd.gauss(0, 1) for _ in range(25)]
        m = sum(xs) / 25
        e = 2.064 * math.sqrt(sum((v - m) ** 2 for v in xs) / 24) / 5
        bad = abs(m) > e
        miss += bad
        a.line([k, k], [m - e, m + e], RED if bad else BLUE, 2.2)
        a.dots([k], [m], RED if bad else BLUE, 3)
    a.hline(0, INK, "", 1.4)
    f.text(380, 256, f"Đường đen: giá trị thật. Trong 40 khoảng có {miss} khoảng (đỏ) không chứa nó; trung bình dài hạn là 2.", 12, MUTED, "middle")
    return f


@figure
def st_power():
    f = Fig(700, 270, "Sai lầm loại I, loại II và lực kiểm định")
    d, zc = 2.8, 1.96
    a = f.axes(40, 25, 440, 190, (-3.5, 6.5), (0, .45), "", "thống kê kiểm định z", "", range(-3, 7), ())
    a.area(lambda x: gauss(x, d), zc, 6.5, AQUA_L)
    a.area(lambda x: gauss(x, d), -1.5, zc, ORANGE_L)
    a.area(gauss, zc, 4, "#f7b5b5", opacity=1)
    a.area(gauss, -3.5, -zc, "#f7b5b5", opacity=1)
    a.fn(gauss, BLUE)
    a.fn(lambda x: gauss(x, d), AQUA)
    a.vline(zc, INK)
    a.text(0, .41, "H_{0}", 13, BLUE, "middle", bold=True)
    a.text(d, .41, "H_{1}", 13, AQUA, "middle", bold=True)
    a.text(zc, .435, "1,96", 11, INK, dx=-4, anchor="end")
    for y, c, t in ((70, "#f7b5b5", "α/2 mỗi bên = 2,5%"), (96, ORANGE_L, "β = 20%: bỏ sót"), (122, AQUA_L, "lực 1 − β = 80%")):
        f.rect(500, y - 11, 14, 14, c, AXIS, 1)
        f.text(522, y, t, 12)
    f.text(500, 158, "Khoảng cách hai đỉnh là", 12, MUTED)
    f.text(500, 176, "Δ/SE = 1,96 + 0,84 = 2,8.", 12, MUTED)
    f.text(500, 194, "Thêm mẫu thì SE giảm và", 12, MUTED)
    f.text(500, 212, "hai đỉnh tách xa nhau.", 12, MUTED)
    return f


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for func in FIGURES:
        name = func.__name__.replace("_", "-") + ".svg"
        (OUT / name).write_text(func().svg(), encoding="utf-8", newline="\n")
    print(f"{len(FIGURES)} hình -> {OUT}")


if __name__ == "__main__":
    main()
