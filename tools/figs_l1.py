import math
from svglib import Fig, Axes, Phasors, text

PI = math.pi

def gen_end():
    f = Fig(660, 390)
    # poles
    f.add('<rect x="30" y="80" width="95" height="240" rx="10" style="fill:var(--r);fill-opacity:.22;stroke:var(--r);stroke-width:2"/>')
    f.add('<rect x="535" y="80" width="95" height="240" rx="10" style="fill:var(--i);fill-opacity:.22;stroke:var(--i);stroke-width:2"/>')
    f.text(77, 205, 'N', 'xl b tr'); f.text(582, 205, 'S', 'xl b ti')
    for y in (110, 150, 200, 250, 290):
        f.arrow(128, y, 532, y, 'sm', 'fm', 9)
    f.text(330, 58, 'uniform magnetic field  B   (N → S)', 's m')
    cx, cy, R = 330, 200, 92
    f.circle(cx, cy, R, 'grd')
    alpha = 50
    ph = math.radians(90 - alpha)
    ax, ay = cx + R * math.cos(ph), cy - R * math.sin(ph)
    bx, by = cx - R * math.cos(ph), cy + R * math.sin(ph)
    f.line(cx, cy - 122, cx, cy + 122, 'sm dash')
    f.text(cx + 8, cy + 136, 'neutral plane (⊥ B)', 's m', 'start')
    f.line(ax, ay, bx, by, 'wt')
    f.dot(cx, cy, 4)
    for (x, y, sym) in ((ax, ay, 'dot'), (bx, by, 'cross')):
        f.circle(x, y, 11, 'bx')
        if sym == 'dot':
            f.dot(x, y, 3.2, 'fw')
        else:
            f.line(x - 5, y - 5, x + 5, y + 5, 'w thin'); f.line(x - 5, y + 5, x + 5, y - 5, 'w thin')
    f.text(ax + 20, ay + 4, 'a', 'l b i', 'start'); f.text(bx - 20, by + 4, 'b', 'l b i', 'end')
    vx, vy = -math.sin(ph), math.cos(ph)
    L = 52
    f.arrow(ax, ay, ax + vx * L, ay - vy * L, 'sv', 'fv', 10)
    f.text(ax + vx * L - 6, ay - vy * L - 4, 'v', 'l b i tv', 'end')
    f.arrow(ax, ay, ax, ay - vy * L, 'sg thin dash', 'fg', 8)
    f.text(ax + 8, ay - vy * L * .7, 'v sin α', 's tg', 'start')
    rr = 56
    p1 = (cx, cy - rr)
    a2 = 90 - alpha
    p2 = (cx + rr * math.cos(math.radians(a2)), cy - rr * math.sin(math.radians(a2)))
    f.path(f'M{p1[0]:.1f} {p1[1]:.1f} A{rr} {rr} 0 0 1 {p2[0]:.1f} {p2[1]:.1f}', 'sy thin')
    f.text(cx + 6, cy - 62, 'α = ωt', 's b ty', 'start')
    f.text(330, 366, 'Each side cuts field lines at speed  v sin α   →   e = 2 · B · l · v · sin α', 'l')
    f.text(330, 22, 'End view of a rotating coil   ( • current out of page,  × current into page )', 's m')
    return f.svg('End view of a coil rotating in a magnetic field')

def sine_anatomy():
    f = Fig(720, 320)
    ax = Axes(f, 60, 40, 600, 220, 0, 2 * PI + 0.9, -1.35, 1.35)
    ax.frame(grid_x=[PI / 2, PI, 1.5 * PI, 2 * PI], grid_y=[-1, 1], xlabel='', ylabel='v')
    f.text(ax.X(2 * PI + 0.9) + 2, ax.Y(0) - 8, 'ωt', 's m', 'start')
    ax.xticks([(PI / 2, 'π/2'), (PI, 'π'), (1.5 * PI, '3π/2'), (2 * PI, '2π')], 18)
    ax.fill(lambda x: math.sin(x), 0, PI, 0, 'fillv'); ax.fill(lambda x: math.sin(x), PI, 2 * PI, 0, 'fillp')
    ax.curve(lambda x: math.sin(x), 'sv', 300, 0, 2 * PI + 0.7)
    # peak
    ax.dot(PI / 2, 1); ax.hline(1, 'sm dash', 0, PI / 2)
    f.text(ax.X(PI / 2) + 8, ax.Y(1) - 8, 'peak  Vₘ', 's b ty', 'start')
    f.text(ax.X(0) - 8, ax.Y(1) + 4, 'Vₘ', 's m', 'end'); f.text(ax.X(0) - 8, ax.Y(-1) + 4, '−Vₘ', 's m', 'end')
    # peak-to-peak
    xr = 2 * PI + 0.55
    ax.dim(xr, -1, xr, 1)
    f.text(ax.X(xr) + 8, ax.Y(1.05), 'peak-to-', 's m', 'start'); f.text(ax.X(xr) + 8, ax.Y(1.05) + 14, 'peak', 's m', 'start'); f.text(ax.X(xr) + 8, ax.Y(1.05) + 28, '= 2Vₘ', 's b m', 'start')
    # period bracket
    yb = -1.2
    ax.dim(0, yb, 2 * PI, yb)
    f.text(ax.X(PI), ax.Y(yb) + 15, 'one cycle  =  period T  =  2π rad  =  360°', 's')
    # instantaneous
    t1 = 2.2
    ax.vline(t1, 'sm dash', 0, math.sin(t1)); ax.hline(math.sin(t1), 'sm dash', 0, t1)
    ax.dot(t1, math.sin(t1), 'fp'); f.text(ax.X(t1) + 7, ax.Y(math.sin(t1)) - 9, 'instantaneous v(t₁) = Vₘ sin ωt₁', 's tp', 'start')
    f.text(ax.X(0.2), ax.Y(0.0) + 17, 'zero crossing →', 's m', 'start') if False else None
    f.text(ax.X(PI / 2), ax.Y(-0.5), '+ half-cycle', 's tv') if False else None
    return f.svg('Anatomy of a sine wave')

def lead_lag():
    f = Fig(820, 300)
    phi = math.radians(60)
    for k, (title, sgn) in enumerate((('i LAGS v by 60°', -1), ('i LEADS v by 60°', +1))):
        x0 = 30 + k * 400
        ax = Axes(f, x0 + 22, 60, 320, 170, 0, 2 * PI, -1.3, 1.75)
        ax.frame(grid_x=[PI, 2 * PI], grid_y=[], xlabel='', ylabel='')
        f.text(ax.X(2 * PI) + 4, ax.Y(0) - 8, 'ωt', 's m', 'start')
        ax.xticks([(PI, 'π'), (2 * PI, '2π')], 17)
        ax.curve(lambda x: math.sin(x), 'sv', 200)
        ax.curve(lambda x, s=sgn: math.sin(x + s * phi), 'si', 200)
        f.text(x0 + 185, 30, title, 'l b ty')
        xi = PI / 2 - sgn * phi
        f.text(ax.X(PI / 2) + (14 if sgn < 0 else 14), ax.Y(1) - 12, 'v', 'l b i tv') if False else None
        f.text(ax.X(PI / 2) + (-12 if sgn < 0 else 12), ax.Y(1) + 2, 'v', 'l b i tv')
        f.text(ax.X(xi) + (12 if sgn < 0 else -12), ax.Y(1) + 2, 'i', 'l b i ti')
        ax.vline(PI / 2, 'sm dash', 1, 1.38); ax.vline(xi, 'sm dash', 1, 1.38)
        y = 1.38
        ax.dim(min(PI / 2, xi), y, max(PI / 2, xi), y)
        f.text(ax.X((PI / 2 + xi) / 2), ax.Y(y) - 8, 'φ = 60°', 's b')
        who = 'v peaks first' if sgn < 0 else 'i peaks first'
        f.text(x0 + 185, 268, who + '  →  ' + ('i is behind (lags)' if sgn < 0 else 'i is ahead (leads)'), 's m')
    return f.svg('Lag and lead')

def sincos():
    f = Fig(720, 300)
    ax = Axes(f, 60, 30, 600, 200, 0, 2 * PI + 0.6, -1.45, 1.6)
    ax.frame(grid_x=[PI / 2, PI, 1.5 * PI, 2 * PI], xlabel='', ylabel='')
    f.text(ax.X(2 * PI + 0.6) + 14, ax.Y(0) + 4, 'ωt', 's m', 'start')
    ax.xticks([(PI / 2, '90°'), (PI, '180°'), (1.5 * PI, '270°'), (2 * PI, '360°')], 17)
    ax.curve(lambda x: math.sin(x), 'sv', 300, 0, 2 * PI + 0.5)
    ax.curve(lambda x: math.cos(x), 'si', 300, 0, 2 * PI + 0.5)
    ax.dot(0, 1, 'fi'); ax.dot(PI / 2, 1, 'fv')
    ax.vline(PI / 2, 'sm dash', 1, 1.3); ax.vline(0, 'sm dash', 1, 1.3)
    ax.dim(0, 1.3, PI / 2, 1.3)
    f.text(ax.X(PI / 4), ax.Y(1.3) - 8, '90°', 's b')
    f.text(ax.X(PI), ax.Y(-1) + 18, 'cos ωt', 'l b i ti')
    f.text(ax.X(1.5 * PI), ax.Y(-1) + 18, 'sin ωt', 'l b i tv')
    f.text(360, 282, 'cos ωt = sin(ωt + 90°)  — cosine is a sine that started 90° earlier (it leads)', 's m')
    return f.svg('Sine and cosine')

def heat():
    f = Fig(720, 290)
    def loop(x0, ac):
        xa, xb, y1, y2 = x0, x0 + 190, 70, 210
        f.wire((xa, y2), (xa, y1), (xb, y1), (xb, y2), (xa, y2), cls='w') if False else None
        # left source
        if ac:
            f.AC(xa, y2, xa, y1, 'AC', pos='left')
        else:
            f.Vs(xa, y2, xa, y1, 'DC', pos='left')
        f.wire((xa, y1), (xb, y1)); f.wire((xb, y1), (xb, 105)); f.R(xb, 105, xb, 175, 'R', pos='right')
        f.wire((xb, 175), (xb, y2)); f.wire((xb, y2), (xa, y2))
        # heat squiggles
        for dx in (-14, 0, 14):
            f.path(f'M{xb + 62 + dx} 150 q-6 -10 0 -20 t0 -20 t0 -20', 'sr thin')
        f.text(xb + 76, 190, 'heat', 's m')
    loop(60, False); loop(420, True)
    f.text(160, 252, 'steady current  I', 'l b ti'); f.text(520, 252, 'alternating current  i(t)', 'l b ti')
    f.text(160, 40, 'Heat per second:  I²R', 'l b tp'); f.text(520, 40, 'Average heat per second:  (mean of i²)·R', 'l b tp')
    f.text(360, 282, 'RMS value = the steady (DC) current that would heat the resistor exactly as much', 's m') if False else None
    return f.svg('DC and AC heating the same resistor')

def waveforms():
    f = Fig(860, 470)
    specs = [
        ('Sine', lambda x: math.sin(x), '0.637', '0.707', '1.11'),
        ('Full-wave rectified', lambda x: abs(math.sin(x)), '0.637', '0.707', '1.11'),
        ('Half-wave rectified', lambda x: max(0, math.sin(x)), '0.318', '0.500', '1.57'),
        ('Square', lambda x: 1 if (x % (2 * PI)) < PI else -1, '1.000', '1.000', '1.00'),
        ('Triangular', lambda x: (2 / PI) * math.asin(math.sin(x)), '0.500', '0.577', '1.155'),
    ]
    for k, (nm, fn, av, rms, ff) in enumerate(specs):
        col, row = k % 3, k // 3
        x0, y0 = 30 + col * 280, 20 + row * 225
        ax = Axes(f, x0 + 18, y0 + 28, 215, 100, 0, 4 * PI, -1.3, 1.3)
        ax.frame(xlabel='', ylabel='')
        if nm == 'Square':
            pts = []
            n = 4
            ax.curve(fn, 'sv', 800)
        else:
            ax.curve(fn, 'sv', 400)
        f.text(x0 + 125, y0 + 16, nm, 'l b ty')
        f.text(x0 + 125, y0 + 160, f'avg of |v| = {av} Vₘ', 's')
        f.text(x0 + 125, y0 + 176, f'RMS = {rms} Vₘ', 's b')
        f.text(x0 + 125, y0 + 192, f'form factor = {ff}', 's m')
    f.text(30 + 2 * 280 + 125, 20 + 225 + 100, 'form factor = RMS ÷ average', 's m')
    f.text(30 + 2 * 280 + 125, 20 + 225 + 118, 'crest factor = peak ÷ RMS', 's m')
    f.text(30 + 2 * 280 + 125, 20 + 225 + 150, '(average = mean of |v|, the', 's m'); f.text(30 + 2 * 280 + 125, 20 + 225 + 166, 'half-cycle average for symmetric waves)', 's m')
    return f.svg('Common waveforms with average, RMS and form factor')

def argand():
    f = Fig(720, 340)
    ph = Phasors(f, 150, 280, 52)
    ph.axes((-0.6, 4.3), (-0.4, 4.7))
    x, y = 3.0, 4.0
    ph.vec(x, y, '', 'sy', 'fy', 'ty')
    f.text(ph.P(x, y)[0] - 10, ph.P(x, y)[1] - 6, 'z = x + jy', 'b ty', 'end')
    ph.dash(x, 0, x, y); ph.dash(0, y, x, y)
    f.text(ph.P(x, 0)[0], ph.P(x, 0)[1] + 18, 'x  (real part)', 's m')
    f.text(ph.P(0, y)[0] - 8, ph.P(0, y)[1] + 4, 'y', 's m', 'end')
    ph.angle(1.1, 0, math.degrees(math.atan2(y, x)), 'θ', 'sy thin', 's b ty')
    f.text(ph.P(x / 2, y / 2)[0] - 12, ph.P(x / 2, y / 2)[1] + 4, 'r = |z|', 's b ty', 'end')
    X = 420
    f.rect(X - 10, 40, 290, 262, 'bx')
    f.text(X + 135, 68, 'Rectangular → Polar', 'b ty')
    f.text(X + 135, 94, 'r = √(x² + y²)', 'l')
    f.text(X + 135, 118, 'θ = tan⁻¹(y / x)', 'l')
    f.text(X + 135, 156, 'Polar → Rectangular', 'b ty')
    f.text(X + 135, 182, 'x = r cos θ', 'l')
    f.text(X + 135, 206, 'y = r sin θ', 'l')
    f.text(X + 135, 244, 'Here r = 5 and θ = 53.13°', 'l b tg')
    f.text(X + 135, 268, '3 + j4 = 5∠53.13°', 'l b tg')
    f.text(X + 135, 292, 'j = √−1  (engineers avoid i = current)', 's m')
    return f.svg('Complex plane: rectangular and polar form')

def jpowers():
    f = Fig(420, 360)
    cx, cy, R = 210, 175, 100
    f.circle(cx, cy, R, 'grd')
    ph = Phasors(f, cx, cy, 1)
    ph.axes((-150, 150), (-140, 140), False)
    pts = [(1, 0, '1', '0°'), (0, 1, 'j', '90°'), (-1, 0, '−1', '180°'), (0, -1, '−j', '270°')]
    for (x, y, lab, ang) in pts:
        px, py = cx + x * R, cy - y * R
        f.dot(px, py, 6, 'fy')
    f.text(cx + R + 14, cy + 4, '1', 'xl b ty', 'start'); f.text(cx + 8, cy - R - 12, 'j', 'xl b ty', 'start')
    f.text(cx - R - 14, cy + 4, '−1', 'xl b ty', 'end'); f.text(cx + 12, cy + R + 4, '−j', 'xl b ty', 'start')
    # rotation arrows ×j
    for a1, a2 in ((20, 70), (110, 160), (200, 250), (290, 340)):
        f.arc_arrow(cx, cy, R + 30, a1, a2, 'sg thin', 'fg', 8)
    f.text(cx + 100, cy - 104, '×j', 's b tg'); f.text(cx - 100, cy - 104, '×j', 's b tg', 'end')
    f.text(cx - 100, cy + 116, '×j', 's b tg', 'end'); f.text(cx + 100, cy + 116, '×j', 's b tg')
    f.text(cx, 24, 'Multiplying by j rotates a phasor +90°', 'l b'); f.text(cx, 345, 'j² = −1      j³ = −j      j⁴ = 1', 'l ty')
    return f.svg('Powers of j')

def poles():
    f = Fig(760, 330)
    def machine(cx, cy, npole):
        f.circle(cx, cy, 82, 'bx')
        f.circle(cx, cy, 40, 'w fn')
        for k in range(npole):
            a0 = k * 360 / npole - 360 / npole / 2 + 90
            col = 'tr' if k % 2 == 0 else 'ti'
            lab = 'N' if k % 2 == 0 else 'S'
            t = math.radians(k * 360 / npole + 90 + (0 if npole == 2 else 0))
            tx, ty = cx + 62 * math.cos(t), cy - 62 * math.sin(t)
            sty = 'var(--r)' if k % 2 == 0 else 'var(--i)'
            # pole arc
            r1, r2 = 82, 62
            aa, bb = math.radians(a0 + 6), math.radians(a0 + 360 / npole - 6)
            p = lambda r, a: (cx + r * math.cos(a), cy - r * math.sin(a))
            d = (f'M{p(r1,aa)[0]:.1f} {p(r1,aa)[1]:.1f} A{r1} {r1} 0 0 0 {p(r1,bb)[0]:.1f} {p(r1,bb)[1]:.1f} '
                 f'L{p(r2,bb)[0]:.1f} {p(r2,bb)[1]:.1f} A{r2} {r2} 0 0 1 {p(r2,aa)[0]:.1f} {p(r2,aa)[1]:.1f} Z')
            f.add(f'<path d="{d}" style="fill:{sty};fill-opacity:.35;stroke:{sty};stroke-width:1.5"/>')
            f.text(tx, ty + 5, lab, 'l b ' + col)
        f.line(cx - 36, cy, cx + 36, cy, 'wt')
        f.dot(cx, cy, 4)
    machine(190, 105, 2); machine(570, 105, 4)
    f.text(190, 222, '2-pole machine  (p = 1 pair)', 'b'); f.text(570, 222, '4-pole machine  (p = 2 pairs)', 'b')
    f.text(190, 246, '1 revolution = 1 cycle', 's m'); f.text(570, 246, '1 revolution = 2 cycles', 's m')
    f.text(190, 278, 'f = p · n   (n in rev/s)', 'l b ty'); f.text(570, 278, '50 Hz → n = 25 rev/s = 1500 rpm', 'l b ty')
    f.text(380, 312, 'General:  f = P·N / 120   (P = number of poles, N in rpm)', 's m')
    return f.svg('Two-pole and four-pole generators')

def phasor_add():
    f = Fig(680, 330)
    ph = Phasors(f, 110, 290, 26)
    ph.axes((-0.5, 10.5), (-0.5, 10.5))
    ph.vec(8, 0, 'V₁ = 8∠0°', 'sv', 'fv', 'tv', ldx=-4, ldy=20, anchor='end')
    ph.vec(0, 6, 'V₂ = 6∠90°', 'si', 'fi', 'ti', start=(8, 0), ldx=10, ldy=4)
    ph.vec(8, 6, 'V₁ + V₂ = 10∠36.87°', 'sp', 'fp', 'tp', ldx=-8, ldy=-10, anchor='end')
    ph.dash(0, 6, 8, 6, 'sm dash'); ph.vec(0, 6, '', 'si dash', 'fi', 'ti')
    ph.angle(2.6, 0, 36.87, '36.87°', 'sy thin', 's b ty', ldx=-8, ldy=6)
    f.rect(440, 60, 220, 190, 'bx')
    f.text(550, 90, 'Phasors add like arrows:', 'b ty')
    f.text(550, 120, 'tip to tail', 'l')
    f.text(550, 156, '8 + j0', 'l tv'); f.text(550, 178, '+ 0 + j6', 'l ti'); f.line(480, 188, 620, 188, 'sm')
    f.text(550, 210, '= 8 + j6 = 10∠36.87°', 'l b tp')
    f.text(550, 236, '→ 10 sin(ωt + 36.87°)', 's m')
    return f.svg('Adding two phasors')

def _poly(ax, pts, cls='sv'):
    d = 'M' + ' L'.join(f'{ax.X(x):.1f} {ax.Y(y):.1f}' for x, y in pts)
    ax.f.path(d, cls)

def h_pulses():
    f = Fig(860, 520)
    # (a) rectangular pulse train, period 1 (units of T)
    def panel(x0, y0, title, ymin, ymax, xmax, draw, notes, ticks):
        ax = Axes(f, x0 + 26, y0 + 34, 330, 110, 0, xmax, ymin, ymax)
        ax.frame(xlabel='', ylabel='')
        draw(ax)
        for xv, lab in ticks:
            f.text(ax.X(xv), ax.Y(ymin) + 16, lab, 's m')
        f.text(x0 + 190, y0 + 16, title, 'l b ty')
        for k, (t, c) in enumerate(notes):
            f.text(x0 + 190, y0 + 176 + 17 * k, t, c)
        return ax
    def a(ax):
        pts = [(0, 0), (0, 1), (.5, 1), (.5, 0), (1, 0), (1, 1), (1.5, 1), (1.5, 0), (2, 0), (2, 1), (2.5, 1), (2.5, 0), (3, 0)]
        _poly(ax, pts)
        ax.hline(.5, 'sg dash')
        f.text(ax.X(3) - 4, ax.Y(.5) - 6, 'avg', 's tg', 'end')
    def b(ax):
        t = 2 / 3
        pts = [(0, 0), (0, 1), (t, 1), (t, 0), (1, 0), (1, -1), (1 + t, -1), (1 + t, 0), (2, 0), (2, 1), (2 + t, 1), (2 + t, 0), (3, 0), (3, -1), (3 + t, -1), (3 + t, 0), (4, 0)]
        _poly(ax, pts)
    def c(ax):
        N = 60
        pts = [(0, 0)]
        for k in range(0, 4):
            x0 = k * PI
            pts += [(x0 + PI / 2, 0), (x0 + PI / 2, 1)]
            pts += [(x0 + PI / 2 + PI / 2 * i / N, math.sin(PI / 2 + PI / 2 * i / N)) for i in range(1, N + 1)]
            pts += [(x0 + PI, 0)]
        _poly(ax, pts)
    def d(ax):
        pts = [(0, 0), (1, 1), (2, 0), (3, 0), (4, 1), (5, 0), (6, 0), (7, 1)]
        _poly(ax, pts)
        ax.hline(1, 'sm dash')
        f.text(ax.X(0) - 8, ax.Y(1) + 4, 'z', 's ty', 'end')
    panel(20, 10, '12.4(a)  pulses, period T', -.15, 1.25, 3, a,
          [('average = V/2', 's b tg'), ('RMS = V/√2 = 0.707 V', 's b tp')], [(0, '0'), (.5, 'T/2'), (1, 'T'), (1.5, '3T/2'), (2, '2T'), (2.5, '5T/2'), (3, '3T')])
    panel(440, 10, '12.4(b)  ±V pulses, period 2T', -1.3, 1.3, 4, b,
          [('full-cycle average = 0   (half-cycle average = 2V/3)', 's b tg'), ('RMS = V√(2/3) = 0.816 V', 's b tp')], [(0, '0'), (2 / 3, '2T/3'), (1, 'T'), (5 / 3, '5T/3'), (2, '2T'), (3, '3T'), (4, '4T')])
    panel(20, 265, 'Extra practice  (Fig. 12.7c)  one quarter-sine per half-cycle', -.15, 1.25, 4 * PI, c,
          [('average = Vₘ/π = 0.318 Vₘ', 's b tg'), ('RMS = Vₘ/2 = 0.500 Vₘ', 's b tp')], [(0, '0'), (PI, 'π'), (2 * PI, '2π'), (3 * PI, '3π'), (4 * PI, '4π')])
    panel(440, 265, 'Extra practice  (Fig. 12.7d)  triangle pulses, period 3 s', -.15, 1.25, 7, d,
          [('average = z/3 = 0.333 z', 's b tg'), ('RMS = z√2/3 = 0.471 z', 's b tp')], [(0, '0'), (1, '1'), (2, '2'), (3, '3'), (4, '4'), (5, '5'), (6, '6')])
    return f.svg('Four waveforms from Handout 1 with their average and RMS values')

def h_trap():
    f = Fig(820, 330)
    ax = Axes(f, 60, 40, 420, 210, 0, 8, -5.8, 5.8)
    ax.frame(xlabel='', ylabel='')
    pts = [(0, 0), (1, 5), (3, 5), (4, 0), (5, 0), (6, -5), (7, -5), (8, 0)]
    _poly(ax, pts)
    for xv in range(0, 9):
        f.text(ax.X(xv), ax.Y(-5.8) + 16, str(xv), 's m')
    f.text(ax.X(4), ax.Y(-5.8) + 34, 't (ms)', 's m')
    for xv, yv, lab in [(1.25, 1.6, 'ramp up'), (2, 3.6, 'flat top'), (2.75, 1.6, 'ramp down')]:
        f.text(ax.X(xv), ax.Y(yv), lab, 's ty')
    f.text(ax.X(0) - 8, ax.Y(5) + 4, '5 V', 's m', 'end')
    f.text(ax.X(2), ax.Y(5.8) - 6, 'positive half-cycle (4 ms): the only part we integrate', 's tg')
    f.text(ax.X(6), ax.Y(2.4), 'negative half: mirror image', 's m')
    for k, (t, c) in enumerate([('Area of the half-cycle', 'l b ty'), ('ramp up 2.5 + flat 10 + ramp down 2.5', 's'), ('= 15 V·ms → average = 15 ÷ 4 = 3.75 V', 's b tg'),
                                ('Area of v²', 'l b ty'), ('ramps 8.33 + 8.33, flat 50', 's'), ('= 66.7 V²·ms → mean = 16.67 → RMS = 4.082 V', 's b tp')]):
        f.text(650, 90 + 24 * k + (10 if k >= 3 else 0), t, c)
    return f.svg('Trapezoidal voltage waveform with average and RMS')

def sym_asym():
    """symmetric vs unsymmetric waveforms: shaded positive and negative areas"""
    f = Fig(900, 560)
    def area(ax, fn, x0, x1, n=240):
        # positive area green, negative area pink
        for sign, cls in ((1, 'fillg'), (-1, 'fillp')):
            pts = [(ax.X(x0), ax.Y(0))]
            for k in range(n + 1):
                x = x0 + (x1 - x0) * k / n
                y = fn(x)
                pts.append((ax.X(x), ax.Y(max(y, 0) if sign > 0 else min(y, 0))))
            pts.append((ax.X(x1), ax.Y(0)))
            f.add('<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + f' Z" class="{cls}"/>')
    def panel(x0, y0, title, fn, xmax, ymin, ymax, ticks, yt, notes, n=500):
        ax = Axes(f, x0 + 40, y0 + 34, 340, 120, 0, xmax, ymin, ymax)
        ax.frame(xlabel='', ylabel='')
        area(ax, fn, 0, xmax, n)
        ax.curve(fn, 'sv', n)
        for xv, lab in ticks: f.text(ax.X(xv), ax.Y(0) + 16 if ymin >= -0.01 else ax.Y(ymin) + 16, lab, 's m')
        for yv, lab in yt: f.text(ax.X(0) - 6, ax.Y(yv) + 4, lab, 's m', 'end')
        f.text(x0 + 210, y0 + 16, title, 'l b ty')
        for k, (t, c) in enumerate(notes): f.text(x0 + 210, y0 + 186 + 17 * k, t, c)
    sq = lambda x: 10 if x < 2 else -4
    panel(10, 5, '(a) SYMMETRIC: sine', lambda x: math.sin(x), 2 * PI, -1.3, 1.3, [(PI, 'π'), (2 * PI, '2π')], [(1, 'Vₘ'), (-1, '−Vₘ')],
          [('area above = area below', 's b tg'), ('full-cycle mean = 0, half-cycle average = 0.637 Vₘ', 's')])
    panel(460, 5, '(b) UNSYMMETRIC: +10 V for 2 ms, −4 V for 6 ms', sq, 8, -5.2, 11.5, [(2, '2'), (8, '8 ms')], [(10, '10'), (-4, '−4')],
          [('area above 20, area below 24 → mean = −0.5 V', 's b tg'), ('mean of |v| = 5.5 V,  RMS = √37 = 6.08 V', 's')], 800)
    panel(10, 280, '(c) UNSYMMETRIC: half-wave rectified sine', lambda x: max(0.0, math.sin(x)), 2 * PI, -0.3, 1.3, [(PI, 'π'), (2 * PI, '2π')], [(1, 'Vₘ')],
          [('no negative area at all → mean = Vₘ/π = 0.318 Vₘ', 's b tg'), ('RMS = Vₘ/2', 's')])
    panel(460, 280, '(d) UNSYMMETRIC: sine on a DC level', lambda x: 5 + 8 * math.sin(x), 2 * PI, -4, 14, [(PI, 'π'), (2 * PI, '2π')], [(13, '13'), (5, '5'), (-3, '−3')],
          [('shifted up: more area above → mean = 5 V (the DC level)', 's b tg'), ('RMS = √(5² + 8²/2) = 7.55 V', 's')])
    return f.svg('Symmetric and unsymmetric waveforms with their positive and negative areas')

def dc_ac_split():
    f = Fig(900, 330)
    ax = Axes(f, 50, 40, 380, 190, 0, 2 * PI, -4.5, 14.5)
    ax.frame(xlabel='', ylabel='')
    ax.curve(lambda x: 5 + 8 * math.sin(x), 'sv', 400)
    ax.hline(5, 'sg dash'); ax.curve(lambda x: 8 * math.sin(x), 'si', 400)
    f.text(ax.X(0) - 6, ax.Y(5) + 4, '5', 's tg b', 'end')
    f.text(ax.X(PI) + 40, ax.Y(11.5), 'v = 5 + 8 sin θ', 's tv b', 'start')
    f.text(ax.X(1.5 * PI) + 4, ax.Y(-3) + 18, 'ac part 8 sin θ', 's ti b', 'start')
    f.text(ax.X(PI) + 4, ax.Y(5) - 7, 'dc part = mean = 5 V', 's tg b', 'start')
    f.text(ax.X(PI), ax.Y(-4.5) + 18, 'θ', 's m')
    # stacked bar of mean squares
    bx, by, bw = 620, 40, 80
    sc = 190 / 57
    f.rect(bx, by + 190 - 25 * sc, bw, 25 * sc, 'bx')
    f.add(f'<rect x="{bx}" y="{by + 190 - 25 * sc}" width="{bw}" height="{25 * sc}" class="fillg" />')
    f.add(f'<rect x="{bx}" y="{by + 190 - 57 * sc}" width="{bw}" height="{32 * sc}" class="filli" />')
    f.rect(bx, by + 190 - 57 * sc, bw, 57 * sc, 'bx', 0)
    f.text(bx + bw / 2, by + 190 - 12.5 * sc + 5, '25', 'l b tg'); f.text(bx + bw / 2, by + 190 - 41 * sc + 5, '32', 'l b ti')
    f.text(bx + bw + 16, by + 190 - 12.5 * sc + 5, 'V_{dc}² = 5² = 25', 's tg b', 'start')
    f.text(bx + bw + 16, by + 190 - 41 * sc + 5, 'V_{ac,rms}² = 8²/2 = 32', 's ti b', 'start')
    f.text(bx + bw / 2, by - 8, 'mean of v²  =  57', 'l b ty')
    f.text(bx + bw / 2, by + 190 + 26, 'V_{rms} = √57 = 7.55 V', 'l b tp')
    return f.svg('A signal with a DC level: its mean square is the DC square plus the AC mean square')

FIGS = {
    'l1_gen_end': gen_end, 'l1_sine_anatomy': sine_anatomy, 'l1_leadlag': lead_lag, 'l1_sincos': sincos,
    'l1_heat': heat, 'l1_waveforms': waveforms, 'l1_argand': argand, 'l1_jpowers': jpowers,
    'l1_poles': poles, 'l1_phasor_add': phasor_add,
    'l1_h_pulses': h_pulses, 'l1_h_trap': h_trap, 'l1_sym_asym': sym_asym, 'l1_dc_ac': dc_ac_split,
}
