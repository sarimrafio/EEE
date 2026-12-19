"""Redrawn figures for the revised question bank (qb2_ prefix)."""
import math
from svglib import Fig, Axes, Phasors

FIGS = {}
CAPTIONS = {}   # question id -> [(figure name, caption)]


def fig(qid, name, cap):
    def deco(fn):
        FIGS[name] = fn
        CAPTIONS.setdefault(qid, []).append((name, cap))
        return fn
    return deco


# ====================================================================== helper: ladder / loop circuits
class Ckt:
    """Left-to-right circuit builder: a top rail and a bottom rail, with series parts on a rail and
    vertical parts (sources, shunts) between them.  Every call advances the cursor."""

    def __init__(self, w, h, x0=70, yt=80, yb=210, f=None):
        self.f = f or Fig(w, h)
        self.x, self.yt, self.yb = x0, yt, yb
        self.first = True

    def _dots(self):
        if not self.first:
            self.f.dot(self.x, self.yt); self.f.dot(self.x, self.yb)

    def vert(self, kind, label='', value='', pos='right', pol=1, adv=90, **k):
        f = self.f
        self._dots()
        f.comp(kind, self.x, self.yb, self.x, self.yt, label, value, pos=pos, pol=pol, **k)
        if adv:
            f.wire((self.x, self.yt), (self.x + adv, self.yt)); f.wire((self.x, self.yb), (self.x + adv, self.yb))
        self.first = False
        self.x += adv
        return self.x - adv

    def src(self, kind, label='', value='', pos='left', pol=1, adv=0, **k):
        return self.vert(kind, label, value, pos=pos, pol=pol, adv=adv, **k)

    def shunt(self, kind, label='', value='', pos='right', adv=100, **k):
        return self.vert(kind, label, value, pos=pos, adv=adv, **k)

    def ser(self, kind, label='', value='', span=140, pos='top', rail='top', **k):
        f = self.f
        a, b = self.x, self.x + span
        if rail == 'top':
            f.comp(kind, a, self.yt, b, self.yt, label, value, pos=pos, **k); f.wire((a, self.yb), (b, self.yb))
        else:
            f.comp(kind, a, self.yb, b, self.yb, label, value, pos='bottom' if pos == 'top' else pos, **k); f.wire((a, self.yt), (b, self.yt))
        self.x = b
        return (a + b) / 2

    def gap(self, d=40):
        f = self.f
        f.wire((self.x, self.yt), (self.x + d, self.yt)); f.wire((self.x, self.yb), (self.x + d, self.yb))
        self.x += d

    def close(self):
        self.f.wire((self.x, self.yt), (self.x, self.yb))

    def terms(self, top='a', bot='b'):
        f = self.f
        f.terminal(self.x, self.yt, top, 'right'); f.terminal(self.x, self.yb, bot, 'right')

    def svg(self, label):
        return self.f.svg(label)


def lab_polar(z, nd=3):
    """'|z|∠θ°' text for labels."""
    import cmath
    m, a = abs(z), math.degrees(cmath.phase(z))
    return f'{m:.{nd}g}∠{a:.1f}°'


# ====================================================================== helper: phasor / triangle / loop figures
import cmath

_PC = [('sg', 'fg', 'tg'), ('sp', 'fp', 'tp'), ('spu', 'fpu', 'tpu'), ('sv', 'fv', 'tv'), ('sr', 'fr', 'tr'), ('si', 'fi', 'ti')]


def phasor_fig(chain, total, cur=None, w=720, h=380, title='', label_total_below=False, cur_frac=0.5, extra_note=''):
    """chain: [(mag, deg, label)] drawn tip to tail; total: (mag, deg, label) drawn from the origin; cur: (mag, deg, label)."""
    f = Fig(w, h)
    pts = [(0.0, 0.0)]
    for m, a, _ in chain:
        x, y = pts[-1]; pts.append((x + m * math.cos(math.radians(a)), y + m * math.sin(math.radians(a))))
    tm, ta, _ = total
    allp = list(pts) + [(tm * math.cos(math.radians(ta)), tm * math.sin(math.radians(ta)))]
    if cur:
        cm = tm * cur_frac
        allp.append((cm * math.cos(math.radians(cur[1])), cm * math.sin(math.radians(cur[1]))))
    xs = [p[0] for p in allp] + [0]; ys = [p[1] for p in allp] + [0]
    bw = max(max(xs) - min(xs), 1e-9); bh = max(max(ys) - min(ys), 1e-9)
    padx, pady = 70, 60
    legw = 300
    k = min((w - legw - 2 * padx) / bw, (h - 2 * pady - (20 if title else 0)) / bh)
    ox = padx + (-min(xs)) * k + ((w - legw - 2 * padx) - bw * k) / 2
    oy = h - pady - (-min(ys)) * k - ((h - 2 * pady) - bh * k) / 2
    P_ = lambda x, y: (ox + x * k, oy - y * k)
    leg = []
    if title: f.text(w / 2, 26, title, 'l b ty')
    f.arrow(*P_(min(xs) - 0.05 * bw, 0), *P_(max(xs) + 0.08 * bw, 0), 'ax', 'fm', 8)
    f.text(*P_(max(xs) + 0.08 * bw, 0), 'Re', 's m', 'start', ' dx="6" dy="16"') if False else f.text(P_(max(xs) + 0.08 * bw, 0)[0] + 4, P_(0, 0)[1] + 16, 'Re', 's m', 'end')
    for i, (m, a, lab) in enumerate(chain):
        s, fc, tc = _PC[i % len(_PC)]
        (x1, y1), (x2, y2) = P_(*pts[i]), P_(*pts[i + 1])
        f.arrow(x1, y1, x2, y2, s, fc, 10)
        nx, ny = -(y2 - y1), (x2 - x1)
        L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        # put the label on the side away from the origin/total
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        side = 1 if ((mx - ox) * nx + (my - oy) * ny) >= 0 else -1
        f.text(mx + side * nx * 16, my + side * ny * 16 + 4, lab.split(' = ')[0], tc + ' b i', 'middle')
        leg.append((lab, tc))
    X1, Y1 = P_(0, 0); X2, Y2 = P_(*allp[len(pts)])
    f.arrow(X1, Y1, X2, Y2, 'sy', 'fy', 11)
    nx, ny = -(Y2 - Y1), (X2 - X1); L = math.hypot(nx, ny) or 1; nx, ny = nx / L, ny / L
    sgn = -1 if not label_total_below else 1
    f.text((X1 + X2) / 2 + sgn * nx * 16, (Y1 + Y2) / 2 + sgn * ny * 16 + 4, total[2].split(' = ')[0], 'ty b i', 'middle')
    leg.append((total[2], 'ty'))
    if cur:
        cm = tm * cur_frac
        cx, cy = P_(cm * math.cos(math.radians(cur[1])), cm * math.sin(math.radians(cur[1])))
        f.arrow(X1, Y1, cx, cy, 'si', 'fi', 10)
        f.text(cx + (10 if cx >= X1 else -10), cy + (14 if cy >= Y1 else -8), cur[2].split(' = ')[0], 'ti b i', 'start' if cx >= X1 else 'end')
        leg.append((cur[2], 'ti'))
    ly = h / 2 - 12 * len(leg)
    for i_, (lab_, tc_) in enumerate(leg):
        f.text(w - legw + 20, ly + i_ * 26, lab_, tc_ + ' b', 'start')
    f.dot(X1, Y1, 3.5, 'fm')
    if extra_note: f.text(w / 2, h - 12, extra_note, 's m')
    return f


def phasor_star(vecs, w=620, h=380, title='', rmax=None, unit_label=''):
    """phasors drawn from the origin: vecs = [(mag, deg, label, cls_index)]"""
    f = Fig(w, h)
    mx = rmax or max(v[0] for v in vecs)
    k = min(w / 2 - 110, h / 2 - 50) / mx
    ox, oy = w / 2, h / 2 + (8 if title else 0)
    if title: f.text(w / 2, 24, title, 'l b ty')
    f.arrow(ox - mx * k * 1.15, oy, ox + mx * k * 1.15, oy, 'ax', 'fm', 8)
    f.arrow(ox, oy + mx * k * 1.1, ox, oy - mx * k * 1.15, 'ax', 'fm', 8)
    f.text(ox + mx * k * 1.15, oy + 16, 'Re', 's m', 'end'); f.text(ox + 10, oy - mx * k * 1.15 + 6, 'Im', 's m', 'start')
    f.circle(ox, oy, mx * k, 'grd')
    for m, a, lab, ci in vecs:
        s, fc, tc = _PC[ci % len(_PC)]
        x2, y2 = ox + m * k * math.cos(math.radians(a)), oy - m * k * math.sin(math.radians(a))
        f.arrow(ox, oy, x2, y2, s, fc, 10)
        dx = 10 if math.cos(math.radians(a)) >= -0.05 else -10
        f.text(x2 + dx, y2 + (-6 if math.sin(math.radians(a)) >= 0 else 16), lab, tc + ' b', 'start' if dx > 0 else 'end')
    return f


def tri_fig(a, b, hyp, a_lab, b_lab, h_lab, ang_lab, w=620, h=300, title='', cls=('sg', 'sv', 'sy')):
    """right triangle: horizontal leg a (>0), vertical leg b (signed), hypotenuse."""
    f = Fig(w, h)
    if title: f.text(w / 2, 26, title, 'l b ty')
    k = min((w - 330) / abs(a), (h - 120) / max(abs(b), 1e-9))
    ox, oy = 150, (h / 2 + 10) + (abs(b) * k / 2 if b > 0 else -abs(b) * k / 2)
    x1, y1 = ox + a * k, oy
    x2, y2 = x1, oy - b * k
    fc = {'sg': 'fg', 'sv': 'fv', 'sy': 'fy', 'sp': 'fp', 'si': 'fi'}
    tc = {'sg': 'tg', 'sv': 'tv', 'sy': 'ty', 'sp': 'tp', 'si': 'ti'}
    f.arrow(ox, oy, x1, y1, cls[0], fc[cls[0]], 10)
    f.arrow(x1, y1, x2, y2, cls[1], fc[cls[1]], 10)
    f.arrow(ox, oy, x2, y2, cls[2], fc[cls[2]], 10)
    up = b >= 0
    f.text((ox + x1) / 2, oy + (22 if up else -12), a_lab, tc[cls[0]] + ' b')
    f.text(x1 + 12, (y1 + y2) / 2 + 5, b_lab, tc[cls[1]] + ' b', 'start')
    f.text((ox + x2) / 2 - 14, (oy + y2) / 2 + (-10 if up else 22), h_lab, tc[cls[2]] + ' b', 'end')
    th = math.degrees(math.atan2(b, a))
    R_ = 54
    f.path(f'M{ox + R_:.1f} {oy:.1f} A{R_} {R_} 0 0 {0 if up else 1} {ox + R_ * math.cos(math.radians(th)):.1f} {oy - R_ * math.sin(math.radians(th)):.1f}', 'sm')
    mid = math.radians(th / 2)
    f.text(ox - 10, oy + (-8 if up else 22), ang_lab, 's b', 'end')
    return f


def sw_loop(src, elems, w=None, h=250, label='', span=None, yt=70, yb=190, x0=None, close=True, gap_end=40):
    """series loop: a source on the left, elems=[(kind,label,value)] along the top, wire back along the bottom."""
    n = len(elems)
    if x0 is None:
        x0 = 80 + (8 * len(str(src[2])) if len(src) > 2 and src[2] else 0)
    span = span or (150 if n <= 3 else 130 if n <= 4 else 110 if n <= 6 else 95)
    w = w or (x0 + n * span + gap_end + 70)
    c = Ckt(w, h, x0=x0, yt=yt, yb=yb)
    kind, lab, val, pol = (list(src) + [1])[:4] if len(src) < 4 else src
    c.src(kind, lab, val, pos='left', pol=pol)
    for e in elems:
        k, l, v = e[:3]
        c.ser(k, l, v, span=span)
    c.gap(gap_end)
    if close: c.close()
    return c


def vlab(f, x, y, s, up=True):
    """+ / − signs"""
    f.text(x, y, s, 'l b')


# ====================================================================== CATEGORY 1: AC series-parallel
def _series_vals(E, Z, ang_E=0):
    return E / Z


def _chain_labels(I, parts, u='V', nd=3):
    out = []
    for lab, z in parts:
        v = I * z
        if abs(v) < 1e-9:
            continue
        out.append((abs(v), math.degrees(cmath.phase(v)), f'{lab} = {abs(v):.{nd}g}∠{math.degrees(cmath.phase(v)):.1f}° {u}'))
    return out


@fig('1.01', 'qb2_1_01', 'The series circuit: $v_s=100\\cos(500t+30^\\circ)$ V, $R=100\\ \\Omega$, $L=0.3$ H, $C=40\\ \\mu$F.')
def f101():
    c = sw_loop(('AC', 'v_s', '100 cos(500t+30°)', 1), [('R', 'R', '100 Ω'), ('L', 'L', '0.3 H'), ('C', 'C', '40 µF')], h=250)
    c.f.loop(c.x - 220, 130, 22, 'i(t)', True)
    return c.svg('Series RLC circuit of question 1.01')


@fig('1.01', 'qb2_1_01p', 'Phasor diagram (peak values): the three element voltages added tip to tail give the source voltage.')
def f101p():
    w = 500; Z = 100 + 1j * (150 - 50); I = P(100, 30) / Z
    ch = _chain_labels(I, [('V_R', 100), ('V_L', 150j), ('V_C', -50j)])
    return phasor_fig(ch, (100, 30, 'V_s = 100∠30° V'), (abs(I), math.degrees(cmath.phase(I)), f'I = {abs(I):.3f}∠{math.degrees(cmath.phase(I)):.0f}° A'), w=760, h=420, cur_frac=.8, title='Phasor diagram').svg('Phasor diagram for 1.01')


from math import pi as _pi


def P(m, deg):
    return cmath.rect(m, math.radians(deg))


@fig('1.02', 'qb2_1_02', 'The series circuit: $e=70.7\\sin377t$ V, $R=4\\ \\Omega$, $X_L=6\\ \\Omega$, $X_C=10\\ \\Omega$.')
def f102():
    c = sw_loop(('AC', 'e', '70.7 sin 377t', 1), [('R', 'R', '4 Ω'), ('L', 'X_L', '6 Ω'), ('C', 'X_C', '10 Ω')])
    c.f.arrow2(c.x - 160, 120, c.x - 160, 120) if False else None
    c.f.cur(c.x + 28, 100, c.x + 28, 158, 'i', lpos=(-14, 0))
    return c.svg('Circuit of question 1.02')


@fig('1.02', 'qb2_1_02z', 'Impedance diagram: $R=4\\ \\Omega$ to the right, net reactance $X_L-X_C=-4\\ \\Omega$ downward (capacitive), $Z_T=5.66\\ \\Omega\\angle-45^\\circ$.')
def f102z():
    return tri_fig(4, -4, 5.657, 'R = 4 Ω', 'X_L − X_C = −4 Ω', 'Z_T = 5.66 Ω', 'θ = −45°', title='Impedance diagram').svg('Impedance diagram 1.02')


@fig('1.03', 'qb2_1_03', 'The series circuit: $e=\\sqrt2(20)\\sin(377t+40^\\circ)$ V, $R=30\\ \\Omega$, $L_1=L_2=0.2$ H, $C=4\\ \\mu$F.')
def f103():
    c = sw_loop(('AC', 'e', '√2(20) sin(377t+40°)', 1), [('R', 'R', '30 Ω'), ('L', 'L_1', '0.2 H'), ('C', 'C', '4 µF'), ('L', 'L_2', '0.2 H')], span=118)
    c.f.cur(c.x + 28, 100, c.x + 28, 158, 'i', lpos=(-14, 0))
    return c.svg('Circuit of question 1.03')


def _rlc_phasor(E, R, XL, XC, ang=0):
    Z = R + 1j * (XL - XC); I = P(E, ang) / Z
    ch = _chain_labels(I, [('V_R', R), ('V_L', 1j * XL), ('V_C', -1j * XC)])
    return Z, I, ch


@fig('1.03', 'qb2_1_03p', 'Phasor diagram (rms values): $V_R+V_L+V_C=E$ and the current leads the voltage because the circuit is capacitive.')
def f103p():
    Z, I, ch = _rlc_phasor(20, 30, 150.8, 663.1, 40)
    return phasor_fig(ch, (20, 40, 'E = 20∠40° V'), (abs(I), math.degrees(cmath.phase(I)), f'I = {abs(I)*1000:.1f}∠{math.degrees(cmath.phase(I)):.1f}° mA'), w=780, h=440, cur_frac=.35, title='Phasor diagram').svg('Phasor diagram 1.03')


@fig('1.04', 'qb2_1_04', 'The series circuit: $E=100\\angle0^\\circ$ V, $R=8\\ \\Omega$, $X_L=6\\ \\Omega$.')
def f104():
    c = sw_loop(('AC', 'E', '100 V ∠0°', 1), [('R', 'R', '8 Ω'), ('L', 'X_L', '6 Ω')], span=170)
    c.f.cur(c.x + 28, 100, c.x + 28, 158, 'I', lpos=(-14, 0))
    return c.svg('Circuit of question 1.04')


@fig('1.04', 'qb2_1_04p', 'Phasor diagram: $V_R$ is in phase with $I$, $V_L$ leads $I$ by $90^\\circ$, and $V_R+V_L=E$.')
def f104p():
    Z, I, ch = _rlc_phasor(100, 8, 6, 0, 0)
    return phasor_fig(ch, (100, 0, 'E = 100∠0° V'), (abs(I), math.degrees(cmath.phase(I)), 'I = 10∠−36.9° A'), w=700, h=400, cur_frac=.7, label_total_below=True, title='Phasor diagram').svg('Phasor diagram 1.04')


@fig('1.05', 'qb2_1_05', 'Only the source and the coil $X_L=25\\ \\Omega$ are visible in the scan, so they are drawn as a series loop: $e=100\\sin(314t+60^\\circ)$ V.')
def f105():
    c = sw_loop(('AC', 'e', '100 sin(314t+60°)', 1), [('L', 'X_L', '25 Ω')], span=190)
    c.f.cur(c.x + 28, 100, c.x + 28, 158, 'i', lpos=(-14, 0))
    return c.svg('Circuit of question 1.05')


@fig('1.06', 'qb2_1_06', 'A current $i=6\\sin(\\omega t-60^\\circ)$ A enters a capacitor with $X_C=0.5\\ \\Omega$; $v$ is the voltage across it.')
def f106():
    f = Fig(560, 270)
    f.terminal(90, 70, '', 'left'); f.terminal(90, 200, '', 'left')
    f.wire((94, 70), (330, 70)); f.comp('C', 330, 70, 330, 200, 'X_C', '0.5 Ω', pos='left'); f.wire((330, 200), (94, 200))
    f.cur(120, 50, 230, 50, 'i = 6 sin(ωt − 60°)', lpos=(50, -10))
    f.volt(330, 200, 330, 70, 'v', 50, 'tv', side=1)
    f.line(330, 70, 384, 70, 'sm thin dash'); f.line(330, 200, 384, 200, 'sm thin dash')
    return f.svg('Circuit of question 1.06')


@fig('1.06', 'qb2_1_06w', 'The capacitor current leads its voltage by $90^\\circ$: $v=3\\sin(\\omega t-150^\\circ)$ V (peak $=6\\times0.5$).')
def f106w():
    f = Fig(860, 340)
    ax = Axes(f, 70, 40, 700, 240, 0, 2 * _pi + .6, -6.8, 7.6)
    ax.frame(grid_x=[_pi / 2, _pi, 1.5 * _pi, 2 * _pi], grid_y=[-6, -3, 3, 6])
    ax.xticks([(_pi / 2, '90°'), (_pi, '180°'), (1.5 * _pi, '270°'), (2 * _pi, '360°')], 17)
    ax.yticks([(-6, '−6'), (-3, '−3'), (3, '3'), (6, '6')])
    f.text(ax.X(2 * _pi + .6) + 14, ax.Y(0) + 4, 'ωt', 's m', 'start')
    ax.curve(lambda x: 6 * math.sin(x - _pi / 3), 'si', 300, 0, 2 * _pi + .5)
    ax.curve(lambda x: 3 * math.sin(x - 5 * _pi / 6), 'sv', 300, 0, 2 * _pi + .5)
    f.text(ax.X(5 * _pi / 6 + .2), ax.Y(6) - 4, 'i (A), peak 6', 'ti b', 'start')
    f.text(ax.X(4.6) + 14, ax.Y(3) - 22, 'v (V), peak 3', 'tv b', 'start')
    ax.dim(5 * _pi / 6 + 0.0, -5.3, 4 * _pi / 3 + 0.0, -5.3) if False else None
    f.text(430, 322, 'i peaks at ωt = 150°, v peaks 90° later (ωt = 240°): i leads v by 90°', 's m')
    return f.svg('v and i waveforms of 1.06')


@fig('1.06', 'qb2_1_06p', 'Phasor diagram of $I$ (peak $6\\angle-60^\\circ$ A) and $V$ (peak $3\\angle-150^\\circ$ V).')
def f106p():
    return phasor_star([(6, -60, 'I = 6∠−60° A', 5), (3, -150, 'V = 3∠−150° V', 3)], w=640, h=380, title='Phasor diagram (peak values)', rmax=6).svg('Phasor 1.06')


@fig('1.07', 'qb2_1_07', 'The series circuit: 110 V, 60 Hz supply, coil $1+j8\\ \\Omega$ and a resistor $R=1.5\\ \\Omega$.')
def f107():
    c = sw_loop(('AC', 'E', '110 V, 60 Hz', 1), [('Z', 'Z_{coil}', '1 + j8 Ω'), ('R', 'R', '1.5 Ω')], span=170)
    return c.svg('Circuit of question 1.07')


@fig('1.07', 'qb2_1_07p', 'Phasor diagram: $V_R$ in phase with $I$, $V_{coil}$ leads by its own angle; the two add up to $E$.')
def f107p():
    Z = 2.5 + 8j; I = 110 / Z
    ch = _chain_labels(I, [('V_{coil}', 1 + 8j), ('V_R', 1.5)], nd=4)
    return phasor_fig(ch, (110, 0, 'E = 110∠0° V'), (abs(I), math.degrees(cmath.phase(I)), f'I = {abs(I):.3g}∠{math.degrees(cmath.phase(I)):.1f}° A'), w=720, h=400, cur_frac=.6, label_total_below=True, title='Phasor diagram').svg('Phasor 1.07')


@fig('1.08', 'qb2_1_08', 'A generic series RLC circuit; the phase angle is $\\theta=\\tan^{-1}\\!\\big((X_L-X_C)/R\\big)$.')
def f108():
    c = sw_loop(('AC', 'E', '', 1), [('R', 'R', ''), ('L', 'X_L', ''), ('C', 'X_C', '')])
    return c.svg('Series RLC circuit (generic)')


@fig('1.09', 'qb2_1_09', 'The series circuit: 240 V, 50 Hz supply; coil $L=0.08$ H, $r=4\\ \\Omega$; capacitor $C=8\\ \\mu$F.')
def f109():
    c = sw_loop(('AC', 'E', '240 V, 50 Hz', 1), [('R', 'r', '4 Ω'), ('L', 'L', '0.08 H'), ('C', 'C', '8 µF')])
    return c.svg('Circuit of question 1.09')


def _f110():
    c = sw_loop(('AC', 'e', '√2(20) sin 377t', 1), [('R', 'R_1', '6 Ω'), ('R', 'R_2', '4 Ω'), ('L', 'L_1', '0.05 H'), ('L', 'L_2', '0.05 H'), ('C', 'C_1', '200 µF'), ('C', 'C_2', '200 µF')], span=96)
    c.f.cur(c.x + 28, 100, c.x + 28, 158, 'i', lpos=(-14, 0))
    return c.svg('Series circuit of questions 1.10 and 1.11')


fig('1.10', 'qb2_1_10', 'The series circuit: $e=\\sqrt2(20)\\sin377t$ V; $R_1=6$, $R_2=4\\ \\Omega$; $L_1=L_2=0.05$ H; $C_1=C_2=200\\ \\mu$F (the two capacitors are in series, so $C=100\\ \\mu$F).')(_f110)
fig('1.11', 'qb2_1_11', 'The same circuit as 1.10.')(_f110)


def _f110p():
    Z, I, ch = _rlc_phasor(20, 10, 37.7, 26.53, 0)
    return phasor_fig(ch, (20, 0, 'E = 20∠0° V'), (abs(I), math.degrees(cmath.phase(I)), f'I = {abs(I):.3f}∠{math.degrees(cmath.phase(I)):.1f}° A'), w=740, h=400, cur_frac=.6, label_total_below=True, title='Phasor diagram').svg('Phasor 1.10')


fig('1.10', 'qb2_1_10p', 'Phasor diagram (rms): $V_R+V_L+V_C=E$. The circuit is inductive, so $I$ lags $E$.')(_f110p)
fig('1.11', 'qb2_1_11p', 'The phasor sum of $V_R$, $V_L$ and $V_C$ equals $E$.')(_f110p)


@fig('1.12', 'qb2_1_12', 'Parallel circuit: $i_s=3\\sin(377t+60^\\circ)$ A feeding $R=1.2\\ \\Omega$, $X_L=2\\ \\Omega$, $X_C=5\\ \\Omega$.')
def f112():
    c = Ckt(680, 250, x0=190, yt=60, yb=200)
    c.src('I', 'i_s', '3 sin(377t+60°)', pos='left')
    c.gap(60)
    c.shunt('R', 'R', '1.2 Ω', adv=110)
    c.shunt('L', 'X_L', '2 Ω', adv=110)
    c.shunt('C', 'X_C', '5 Ω', adv=0)
    f = c.f
    for x, l in ((c.x - 220, 'i_R'), (c.x - 110, 'i_L'), (c.x, 'i_C')):
        f.cur(x - 30, 76, x - 30, 108, l, lpos=(-16, 4))
    f.volt(140, 200, 140, 60, 'e', 40, 'tv', side=-1) if False else None
    return c.svg('Circuit of question 1.12')


@fig('1.12', 'qb2_1_12y', 'Admittance diagram: $G=0.833$ S to the right, net susceptance $B_C-B_L=0.2-0.5=-0.3$ S downward; $Y_T=0.885\\angle-19.8^\\circ$ S. Impedance diagram: $Z_T=1.13\\ \\Omega\\angle19.8^\\circ$.')
def f112y():
    G = 1 / 1.2; B = 1 / 5 - 1 / 2
    f = tri_fig(G, B, abs(complex(G, B)), 'G = 0.833 S', 'B_C − B_L = −0.3 S', 'Y_T = 0.885 S', 'θ = −19.8°', w=620, h=290, title='Admittance diagram')
    return f.svg('Admittance diagram 1.12')


@fig('1.12', 'qb2_1_12z', 'Impedance diagram: $Z_T=1/Y_T=1.13\\ \\Omega\\angle19.8^\\circ$ (inductive, so the source current lags nothing: it is the same angle with opposite sign).')
def f112z():
    Z = 1 / complex(1 / 1.2, 1 / 5 - 1 / 2)
    return tri_fig(Z.real, Z.imag, abs(Z), f'R_T = {Z.real:.3f} Ω', f'X_T = {Z.imag:.3f} Ω', f'Z_T = {abs(Z):.3f} Ω', 'θ = 19.8°', w=620, h=290, title='Impedance diagram').svg('Impedance diagram 1.12')


@fig('1.13', 'qb2_1_13', 'Current divider: $I=20\\angle40^\\circ$ A splits into $I_1$ through $R=22\\ \\Omega$ and $I_2$ through $X_{L_1}=60\\ \\Omega$ in series with $X_{L_2}=20\\ \\Omega$.')
def f113():
    c = Ckt(520, 270, x0=90, yt=60, yb=220)
    f = c.f
    f.terminal(90, 60, '', 'left'); f.terminal(90, 220, '', 'left')
    c.x = 130; c.first = True
    f.wire((94, 60), (130, 60)); f.wire((94, 220), (130, 220))
    c.shunt('R', 'R', '22 Ω', adv=170)
    f.wire((c.x, 60), (c.x, 85)); f.comp('L', c.x, 85, c.x, 135, 'X_{L1}', '60 Ω', pos='right', gap=0) if False else None
    f.comp('L', c.x, 60, c.x, 140, 'X_{L1}', '60 Ω', pos='right'); f.comp('L', c.x, 140, c.x, 220, 'X_{L2}', '20 Ω', pos='right')
    f.cur(104, 38, 150, 38, 'I = 20∠40° A', lpos=(10, -10))
    f.cur(152 - 22, 90, 152 - 22, 120, 'I_1', lpos=(-16, 4)) if False else None
    f.cur(116 + 26, 90, 116 + 26, 124, 'I_1', lpos=(-18, 4)) if False else None
    f.cur(c.x - 170 + 28, 92, c.x - 170 + 28, 122, 'I_1', lpos=(-16, 4)) if False else None
    f.cur(158, 90, 158, 124, 'I_1', lpos=(-16, 4))
    f.cur(c.x - 24, 90, c.x - 24, 124, 'I_2', lpos=(-16, 4))
    return c.svg('Circuit of question 1.13')


@fig('1.14', 'qb2_1_14', 'Three parallel branches: $22\\ \\Omega$ resistor, a $6\\ \\Omega$ capacitive reactance and a $2.2\\ \\Omega$ resistor.')
def f114():
    c = Ckt(520, 260, x0=100, yt=60, yb=210)
    f = c.f
    f.terminal(100, 60, '', 'left'); f.terminal(100, 210, '', 'left')
    f.wire((104, 60), (150, 60)); f.wire((104, 210), (150, 210))
    c.x = 150; c.first = True
    c.shunt('R', 'R_1', '22 Ω', adv=120)
    c.shunt('C', 'X_C', '6 Ω', adv=120)
    c.shunt('R', 'R_2', '2.2 Ω', adv=0)
    f.text(70, 130, 'Z_T', 'l b ty', 'end'); f.text(70, 150, 'Y_T', 'l b ty', 'end')
    return c.svg('Circuit of question 1.14')


def stack(f, x, y1, y2, items, pos='right', dots=True, ys=None):
    """vertical chain of series parts between y1 (top) and y2 (bottom); each item (kind,label,value[,pol])."""
    n = len(items)
    if ys is None:
        ys = [y1 + (y2 - y1) * i / n for i in range(n + 1)]
    for i, it in enumerate(items):
        k, l, v = it[:3]
        pol = it[3] if len(it) > 3 else 1
        f.comp(k, x, ys[i + 1], x, ys[i], l, v, pos=pos, pol=pol)
    if dots:
        for y in ys[1:-1]:
            f.dot(x, y)
    return ys


@fig('1.15', 'qb2_1_15', 'The network: $e=\\sqrt2(50)\\sin(2\\pi\\,1000\\,t)$ V, $R_1=300\\ \\Omega$, $L_1=0.1$ H, $C=1\\ \\mu$F in parallel with $L_2=0.2$ H.')
def f115():
    c = Ckt(780, 280, x0=200, yt=70, yb=215)
    f = c.f
    c.src('AC', 'e', '√2(50) sin 2π1000t', pos='left')
    c.ser('R', 'R_1', '300 Ω', span=140)
    xa = c.x
    f.terminal(xa, 70, 'a', 'top'); f.terminal(xa, 215, 'b', 'bottom')
    f.arrow(xa + 22, 215, xa + 22, 70, 'sv dash thin', 'fv', 8); f.text(xa + 34, 148, 'v_{ab}', 'tv b', 'start')
    c.ser('L', 'L_1', '0.1 H', span=150)
    xc = c.x
    c.shunt('C', 'C', '1 µF', adv=150)
    c.shunt('L', 'L_2', '0.2 H', adv=0, pos='left')
    f.cur(xc + 26, 92, xc + 26, 124, 'i_1', lpos=(14, 4))
    f.cur(c.x + 26, 92, c.x + 26, 124, 'i_2', lpos=(14, 4))
    f.text(c.x + 50, 140, '+', 'l b'); f.text(c.x + 50, 160, 'v_1', 'tv b'); f.text(c.x + 50, 188, '−', 'l b')
    f.cur(236, 48, 286, 48, 'i_s', lpos=(0, -10)) if False else None
    return c.svg('Circuit of question 1.15')


@fig('1.16', 'qb2_1_16', 'Voltage divider: $E=120\\angle0^\\circ$ V, $4.7\\ \\text{k}\\Omega$, a $30\\ \\text{k}\\Omega$ coil, $3.3\\ \\text{k}\\Omega$ and a $10\\ \\text{k}\\Omega$ capacitor; $V_1$ and $V_2$ are node voltages.')
def f116():
    c = Ckt(740, 270, x0=170, yt=80, yb=215)
    f = c.f
    c.src('AC', 'E', '120 V ∠0°', pos='left')
    c.ser('R', 'R_1', '4.7 kΩ', span=130)
    x1 = c.x
    c.ser('L', 'X_L', '30 kΩ', span=130)
    x2 = c.x
    c.ser('R', 'R_2', '3.3 kΩ', span=130)
    c.shunt('C', 'X_C', '10 kΩ', adv=0)
    for x, l in ((x1, 'V_1'), (x2, 'V_2')):
        f.dot(x, 80); f.arrow(x - 0, 215, x, 90, 'sv thin', 'fv', 8)
        f.text(x + 12, 150, l, 'tv b', 'start')
    return c.svg('Circuit of question 1.16')


@fig('1.17', 'qb2_1_17', 'Parallel network: a $2\\angle0^\\circ$ A source current into $R=10\\ \\Omega$ in parallel with $X_L=20\\ \\Omega$.')
def f117():
    c = Ckt(640, 260, x0=130, yt=70, yb=210)
    f = c.f
    c.src('I', 'I_s', '2 A ∠0°', pos='left')
    c.gap(70)
    c.shunt('R', 'R', '10 Ω', adv=150)
    c.shunt('L', 'X_L', '20 Ω', adv=0)
    f.cur(c.x - 150 - 28, 92, c.x - 150 - 28, 124, 'I_R', lpos=(-16, 4))
    f.cur(c.x - 28, 92, c.x - 28, 124, 'I_L', lpos=(-16, 4))
    f.text(70, 55, 'Y_T', 'l b ty', 'end') if False else None
    return c.svg('Circuit of question 1.17')


@fig('1.18', 'qb2_1_18', 'Three parallel branches across $E=60\\angle0^\\circ$ V: $X_{L_1}=1\\ \\Omega$ with $R_1=2\\ \\Omega$; $R_2=3\\ \\Omega$; $R_3=16\\ \\Omega$, $X_C=7\\ \\Omega$ and $X_{L_2}=15\\ \\Omega$.')
def f118():
    f = Fig(760, 360)
    yt, yb = 50, 310
    c = Ckt(760, 360, x0=180, yt=yt, yb=yb, f=f)
    c.src('AC', 'E', '60 V ∠0°', pos='left')
    c.gap(90)
    x1 = c.x; c.gap(150)
    x2 = c.x; c.gap(150)
    x3 = c.x
    for x in (x1, x2, x3): f.dot(x, yt); f.dot(x, yb)
    stack(f, x1, yt, yb, [('L', 'X_{L1}', '1 Ω'), ('R', 'R_1', '2 Ω')])
    f.comp('R', x2, yt, x2, yb, 'R_2', '3 Ω', pos='right')
    stack(f, x3, yt, yb, [('R', 'R_3', '16 Ω'), ('C', 'X_C', '7 Ω'), ('L', 'X_{L2}', '15 Ω')])
    f.cur(x1 - 30, yt + 24, x1 - 30, yt + 56, 'I_1', lpos=(-16, 4))
    f.cur(x2 - 30, yt + 24, x2 - 30, yt + 56, 'I_2', lpos=(-16, 4))
    f.cur(x3 - 30, yb - 56, x3 - 30, yb - 24, 'I_3', lpos=(-16, 4)) if False else None
    f.cur(x3 - 30, yt + 24, x3 - 30, yt + 56, 'I_3', lpos=(-16, 4))
    f.cur(120, yt - 12, 160, yt - 12, 'I_s', lpos=(0, -10)) if False else None
    return f.svg('Circuit of question 1.18')


@fig('1.19', 'qb2_1_19', 'The bridge-like network between nodes A, B and C: $R_1=2$, $R_2=3$ (A to B); $X_{C_1}=9$ with $X_L=6$ in series, and $X_{C_2}=2$ (B to C); $R_3=10\\ \\Omega$ (A to C).')
def f119():
    f = Fig(720, 360)
    yA, yB, yC = 50, 175, 310
    xs, xr1, xr2, xr3 = 150, 270, 420, 560
    f.AC(xs, yC, xs, yA, 'E', '50 V ∠0°', pos='left')
    f.wire((xs, yA), (xr3, yA)); f.wire((xs, yC), (xr3, yC))
    f.wire((xr1, yB), (xr2, yB))
    f.comp('R', xr1, yA, xr1, yB, 'R_1', '2 Ω', pos='left'); f.comp('R', xr2, yA, xr2, yB, 'R_2', '3 Ω', pos='right')
    stack(f, xr1, yB, yC, [('C', 'X_{C1}', '9 Ω'), ('L', 'X_L', '6 Ω')], pos='left', dots=True)
    f.comp('C', xr2, yB, xr2, yC, 'X_{C2}', '2 Ω', pos='right')
    f.comp('R', xr3, yA, xr3, yC, 'R_3', '10 Ω', pos='right')
    for x, y in ((xr1, yA), (xr2, yA), (xr1, yC), (xr2, yC), (xr3, yA), (xr3, yC), (xs, yA), (xs, yC)):
        pass
    for x, y in ((xr1, yA), (xr2, yA), (xr3, yA), (xr1, yC), (xr2, yC), (xr3, yC)): f.dot(x, y)
    f.dot(xr1, yB); f.dot(xr2, yB)
    f.text(xs - 10, yA - 12, 'A', 'l b tv', 'end'); f.text(345, yB - 10, 'B', 'l b tv'); f.text(xs - 10, yC + 24, 'C', 'l b tv', 'end')
    f.cur(xs + 30, yA - 18, xs + 80, yA - 18, 'I', lpos=(0, -10))
    return f.svg('Circuit of question 1.19')


@fig('1.20', 'qb2_1_20', '$E=100\\angle0^\\circ$ V feeds $R_1=4\\ \\Omega$; then branch 1 is $R_2=9\\ \\Omega$ with $X_C=7\\ \\Omega$, and branch 2 is $X_L=6\\ \\Omega$ with $R_3=8\\ \\Omega$.')
def f120():
    c = Ckt(760, 310, x0=190, yt=60, yb=250)
    f = c.f
    c.src('AC', 'E', '100 V ∠0°', pos='left')
    c.ser('R', 'R_1', '4 Ω', span=140)
    x1 = c.x
    f.dot(x1, 60); f.dot(x1, 250)
    stack(f, x1, 60, 250, [('R', 'R_2', '9 Ω'), ('C', 'X_C', '7 Ω')])
    c.gap(0)
    c.ser('L', 'X_L', '6 Ω', span=170)
    f.comp('R', c.x, 60, c.x, 250, 'R_3', '8 Ω', pos='right')
    f.wire((x1, 250), (c.x, 250))
    f.cur(250, 88, 300, 88, 'I', lpos=(-14, 18))
    f.cur(x1 - 24, 90, x1 - 24, 122, 'I_1', lpos=(-16, 4)) if False else None
    f.cur(x1 + 28, 100, x1 + 28, 130, 'I_1', lpos=(14, 4)) if False else None
    f.cur(x1 + 16, 44, x1 + 16, 44) if False else None
    f.cur(x1 - 28, 100, x1 - 28, 132, 'I_1', lpos=(-16, 4))
    f.cur(x1 + 34, 44, x1 + 74, 44, 'I_2', lpos=(0, -10))
    return c.svg('Circuit of question 1.20')


@fig('1.21', 'qb2_1_21', '$E=120\\angle60^\\circ$ V feeds two branches: $R_1=3\\ \\Omega$ over $X_{L_1}=4\\ \\Omega$ (node $a$ between them), and $X_C=13\\ \\Omega$ over $X_{L_2}=7\\ \\Omega$ (node $b$).')
def f121():
    f = Fig(720, 340)
    yt, yb = 50, 290
    c = Ckt(720, 340, x0=170, yt=yt, yb=yb, f=f)
    c.src('AC', 'E', '120 V ∠60°', pos='left')
    c.gap(140)
    x1 = c.x; c.gap(230)
    x2 = c.x
    for x in (x1, x2): f.dot(x, yt); f.dot(x, yb)
    stack(f, x1, yt, yb, [('R', 'R_1', '3 Ω'), ('L', 'X_{L1}', '4 Ω')], dots=False)
    stack(f, x2, yt, yb, [('C', 'X_C', '13 Ω'), ('L', 'X_{L2}', '7 Ω')], dots=False)
    ym = (yt + yb) / 2
    f.terminal(x1, ym, 'a', 'left'); f.terminal(x2, ym, 'b', 'right')
    f.arrow(x1 + 8, ym, x2 - 8, ym, 'sv dash thin', 'fv', 8)
    f.text((x1 + x2) / 2, ym - 10, 'V_{ab}', 'tv b')
    f.cur(x1 + 30, yt + 24, x1 + 30, yt + 56, 'I_1', lpos=(14, 4))
    f.text(x2 + 70, yt + 44, '+', 'l b'); f.text(x2 + 70, yt + 80, 'V_C', 'tv b'); f.text(x2 + 70, yt + 112, '−', 'l b')
    return f.svg('Circuit of question 1.21')


@fig('1.22', 'qb2_1_22', '$v_s=20\\cos(4t-15^\\circ)$ V, a $60\\ \\Omega$ resistor, $C=10$ mF and $L=5$ H in parallel; $v_o$ is the voltage across the coil.')
def f122():
    c = Ckt(680, 260, x0=190, yt=70, yb=210)
    f = c.f
    c.src('V', 'v_s', '20 cos(4t−15°)', pos='left')
    c.ser('R', 'R', '60 Ω', span=150)
    c.shunt('C', 'C', '10 mF', adv=150)
    c.shunt('L', 'L', '5 H', adv=0, pos='left') if False else c.shunt('L', 'L', '5 H', adv=0)
    f.text(c.x + 66, 118, '+', 'l b'); f.text(c.x + 66, 146, 'v_o', 'tv b'); f.text(c.x + 66, 178, '−', 'l b')
    return c.svg('Circuit of question 1.22')


@fig('1.23', 'qb2_1_23', '$v_s(t)=20\\sin(100t-40^\\circ)$ V; $10\\ \\Omega$ in series, then $0.2$ H in parallel with ($30\\ \\Omega$ in series with $0.5$ mF); $i_x$ is the current in the capacitor branch.')
def f123():
    c = Ckt(780, 260, x0=190, yt=70, yb=210)
    f = c.f
    c.src('V', 'v_s', '20 sin(100t−40°)', pos='left')
    c.ser('R', 'R_1', '10 Ω', span=140)
    c.shunt('L', 'L', '0.2 H', adv=60)
    c.ser('R', 'R_2', '30 Ω', span=140)
    c.shunt('C', 'C', '0.5 mF', adv=0)
    f.cur(c.x - 28, 100, c.x - 28, 130, 'i_x', lpos=(-16, 4))
    return c.svg('Circuit of question 1.23')


# ====================================================================== CATEGORY 2: network analysis
def _grid_wires(f, xs, ys, skip=()):
    pass


@fig('2.01', 'qb2_2_01', 'The two-source network of four meshes; the bottom-left and bottom-right resistors are $5\\ \\Omega$ each. Mesh currents $I_1\\ldots I_4$ are clockwise.')
def f201():
    f = Fig(860, 440)
    xl, xm, xr = 230, 440, 640
    yt, ym, yb = 60, 215, 380
    # top row: j20 (xl..xm) ; R1 (xm..xr)
    f.comp('L', xl, yt, xm, yt, 'j20 Ω', '', pos='top'); f.comp('R', xm, yt, xr, yt, 'R_1', '80 Ω', pos='top')
    # middle row: 6 ohm (xl..xm), j15 (xm..xr)
    f.comp('R', xl, ym, xm, ym, '6 Ω', '', pos='top'); f.comp('L', xm, ym, xr, ym, 'j15 Ω', '', pos='top')
    # bottom row: 5 ohm | gnd | 5 ohm
    f.comp('R', xl, yb, xm, yb, '5 Ω', '', pos='bottom'); f.comp('R', xm, yb, xr, yb, '5 Ω', '', pos='bottom')
    # left column: 10 ohm (yt..ym), E1 (ym..yb)
    f.comp('R', xl, yt, xl, ym - 0, '10 Ω', '', pos='left') if False else None
    f.wire((xl, yt), (xl, 120)); f.comp('R', xl, 120, xl, 190, '10 Ω', '', pos='left'); f.wire((xl, 190), (xl, ym))
    f.comp('V', xl, yb, xl, ym, 'E_1', '25∠0° V', pos='left', pol=1)
    # middle column: -j20 (yt..ym) , 10 ohm (ym..yb)
    f.comp('C', xm, yt, xm, ym, '−j20 Ω', '', pos='right'); f.comp('R', xm, ym, xm, yb, '10 Ω', '', pos='right')
    # right column: E2 over -j20
    f.comp('V', xr, ym, xr, yt, 'E_2', '75∠20° V', pos='right', pol=1)
    f.comp('C', xr, yb, xr, ym, '−j20 Ω', '', pos='right')
    for x, y in ((xl, yt), (xm, yt), (xr, yt), (xl, ym), (xm, ym), (xr, ym), (xl, yb), (xm, yb), (xr, yb)): f.dot(x, y)
    f.gnd(xm, yb)
    f.text(xm + 12, yb + 38, 'G', 'l b', 'start')
    cx = ((xl + xm) / 2, (xm + xr) / 2); cy = ((yt + ym) / 2 + 6, (ym + yb) / 2 + 6)
    f.loop(cx[0], cy[0], 24, 'I_1', True); f.loop(cx[1], cy[0], 24, 'I_2', True)
    f.loop(cx[0], cy[1], 24, 'I_3', True); f.loop(cx[1], cy[1], 24, 'I_4', True)
    return f.svg('Circuit of question 2.01')


@fig('2.02', 'qb2_2_02', 'Four meshes with two current sources ($4\\angle0^\\circ$ A, $3\\angle0^\\circ$ A) and a $10\\angle0^\\circ$ V source; $V_o$ is the voltage across the lower $-j2\\ \\Omega$ capacitor.')
def f202():
    f = Fig(780, 440)
    xl, xm, xr = 190, 390, 590
    yt, ym, yb = 50, 215, 380
    f.wire((xl, yt), (xr, yt)); f.wire((xl, yb), (xr, yb))
    f.wire((xl, yt), (xl, 90)); f.comp('C', xl, 90, xl, ym, '−j4 Ω', '', pos='left') if False else None
    f.comp('C', xl, yt, xl, ym, '−j4 Ω', '', pos='left')
    f.comp('V', xl, yb, xl, ym, '10∠0° V', '', pos='left', pol=1)
    f.comp('I', xm, ym, xm, yt, '4∠0° A', '', pos='right', pol=1)
    f.comp('C', xm, yb, xm, ym, '−j2 Ω', '', pos='left')
    f.comp('R', xr, yt, xr, ym, '6 Ω', '', pos='right')
    f.comp('I', xr, yb, xr, ym, '3∠0° A', '', pos='right', pol=1)
    f.comp('R', xl, ym, xm, ym, '8 Ω', '', pos='top'); f.comp('L', xm, ym, xr, ym, 'j5 Ω', '', pos='top')
    for x, y in ((xl, yt), (xm, yt), (xr, yt), (xl, ym), (xm, ym), (xr, ym), (xl, yb), (xm, yb), (xr, yb)): f.dot(x, y)
    f.loop((xl + xm) / 2 - 20, (yt + ym) / 2 + 6, 22, 'I_3', True); f.loop((xm + xr) / 2 + 40, (yt + ym) / 2 + 6, 22, 'I_y', True)
    f.loop((xl + xm) / 2 - 20, (ym + yb) / 2 + 6, 22, 'I_2', True); f.loop((xm + xr) / 2 + 40, (ym + yb) / 2 + 6, 22, 'I_1', True)
    f.text(xm + 70, 290, '+', 'l b'); f.text(xm + 70, 316, 'V_o', 'tv b'); f.text(xm + 70, 346, '−', 'l b')
    return f.svg('Circuit of question 2.02')


@fig('2.03', 'qb2_2_03', 'Two meshes: $E_1=220\\angle0^\\circ$ V and $E_2=100\\angle90^\\circ$ V; $R_1=3\\ \\Omega$ in series with $j4\\ \\Omega$ on top; two $15\\ \\Omega$ resistors and a $-j10\\ \\Omega$ capacitor to ground.')
def f203():
    f = Fig(800, 430)
    xl, xm, xr = 230, 420, 610
    yt, ym, yb = 60, 190, 340
    xc = (xl + xr) / 2
    f.comp('R', xl, yt, xc - 8, yt, 'R_1', '3 Ω', pos='top'); f.comp('L', xc + 8, yt, xr, yt, 'j4 Ω', '', pos='top')
    f.wire((xc - 8, yt), (xc + 8, yt))
    f.wire((xl, yt), (xl, ym)); f.wire((xr, yt), (xr, ym))
    f.comp('V', xl, yb, xl, ym, 'E_1', '220∠0° V', pos='left', pol=1)
    f.comp('V', xr, yb, xr, ym, 'E_2', '100∠90° V', pos='right', pol=1)
    f.comp('R', xl, ym, xm, ym, '15 Ω', '', pos='top'); f.comp('R', xm, ym, xr, ym, '15 Ω', '', pos='top')
    f.comp('C', xm, ym, xm, yb, '−j10 Ω', '', pos='right')
    f.wire((xl, yb), (xr, yb))
    for x, y in ((xm, ym), (xl, ym), (xr, ym), (xm, yb), (xl, yb), (xr, yb), (xl, yt), (xr, yt)): f.dot(x, y)
    f.gnd(xm, yb)
    f.loop(xc, (yt + ym) / 2 + 6, 24, 'I_1', True)
    f.loop((xl + xm) / 2 - 10, (ym + yb) / 2 + 6, 24, 'I_2', True)
    f.loop((xm + xr) / 2 + 40, (ym + yb) / 2 + 6, 24, 'I_3', True)
    return f.svg('Circuit of question 2.03')


@fig('2.04', 'qb2_2_04', 'Nodal circuit: $E_1=2\\angle0^\\circ$ V with $X_L=2\\ \\Omega$, $R=4\\ \\Omega$ in the centre, and $E_2=6\\angle0^\\circ$ V with $X_C=1\\ \\Omega$; $I_1$ is the left-branch current.')
def f204():
    f = Fig(780, 400)
    xl, xm, xr = 200, 400, 600
    yt, yb = 60, 330
    f.wire((xl, yt), (xr, yt)); f.wire((xl, yb), (xr, yb))
    stack(f, xl, yt, yb, [('L', 'X_L', '2 Ω'), ('V', 'E_1', '2∠0° V', 1)], pos='left', ys=[yt, 165, yb - 0] if False else [yt, 170, yb])
    f.comp('R', xm, yt, xm, yb, 'R', '4 Ω', pos='right')
    stack(f, xr, yt, yb, [('C', 'X_C', '1 Ω'), ('V', 'E_2', '6∠0° V', 1)], pos='right', ys=[yt, 170, yb])
    for x in (xl, xm, xr): f.dot(x, yt); f.dot(x, yb)
    f.gnd(xm, yb)
    f.cur(xl + 30, 150, xl + 30, 110, 'I_1', lpos=(16, 4))
    return f.svg('Circuit of question 2.04')


@fig('2.05', 'qb2_2_05', 'The five-node network: $E_1=20\\angle0^\\circ$ V and $E_2=40\\angle60^\\circ$ V in two outer branches; the reference node is bottom-left. Values as read from the scan.')
def f205():
    f = Fig(860, 520)
    T, O, G, B = (430, 50), (430, 270), (130, 430), (730, 430)
    f.comp('R', *T, 280, 240, 'R_1', '5 Ω', pos='left') if False else None
    # T-G : 5 ohm then E1
    mx, my = (T[0] + G[0]) / 2, (T[1] + G[1]) / 2
    f.comp('R', T[0], T[1], mx + 45, my - 75, '', '5 Ω', pos='left') if False else None
    f.wire(T, (T[0] - 40, T[1] + 50)) if False else None
    f.comp('R', T[0], T[1], (T[0] + G[0]) / 2 + 20, (T[1] + G[1]) / 2 - 60 + 0, 'R_1', '5 Ω', pos='left') if False else None
    f.comp('R', T[0], T[1], 300, 190, 'R_1', '5 Ω', pos='left') if False else None
    # explicit points along T-G line
    def pt(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    p1, p2 = pt(T, G, 0.5), pt(T, G, 0.5)
    f.comp('R', *T, *pt(T, G, 0.5), 'R_1', '5 Ω', pos='left')
    f.comp('AC', *G, *pt(T, G, 0.5), 'E_1', '20∠0° V', pos='left'); f.text(G[0] + 34, G[1] - 58, '+', 'l b tv')
    f.comp('R', *T, *pt(T, B, 0.5), 'R_2', '4 Ω', pos='right')
    f.comp('AC', *B, *pt(T, B, 0.5), 'E_2', '40∠60° V', pos='right'); f.text(B[0] - 44, B[1] - 66, '+', 'l b tv')
    f.comp('L', *T, *O, 'X_{L}', '5 Ω', pos='right')
    f.comp('C', *O, *G, 'X_C', '6 Ω', pos='left')
    f.comp('R', *O, *B, 'R_3', '4 Ω', pos='right')
    f.comp('R', *G, 380, 430, 'R_4', '6 Ω', pos='bottom')
    f.comp('L', 380, 430, *B, 'X_{L2}', '8 Ω', pos='bottom')
    for p in (T, O, G, B): f.dot(*p)
    f.gnd(*G)
    f.text(T[0] + 14, T[1] - 8, 'T', 'l b', 'start'); f.text(O[0] + 14, O[1] + 4, 'O', 'l b', 'start')
    f.text(B[0] + 14, B[1] - 8, 'B', 'l b', 'start')
    f.cur(T[0] - 30, 150, T[0] - 30, 190, 'I', lpos=(-14, 4))
    return f.svg('Circuit of question 2.05')


@fig('2.06', 'qb2_2_06', 'Two current sources ($2\\angle0^\\circ$ A, $4\\angle0^\\circ$ A) and a $10\\angle90^\\circ$ V source; find $I_o$ in the top wire.')
def f206():
    f = Fig(800, 420)
    xl, xm, xr = 180, 400, 620
    yt, ym, yb = 60, 190, 340
    f.wire((xl, yt), (xr, yt)); f.wire((xl, yb), (xr, yb))
    f.comp('I', xl, ym, xl, yt, '2∠0° A', '', pos='left', pol=1)
    f.comp('R', xl, yb, xl, ym, '1 Ω', '', pos='left')
    f.comp('R', xm, ym, xm, yt, '2 Ω', '', pos='right')
    f.comp('I', xm, yb, xm, ym, '4∠0° A', '', pos='right', pol=1)
    f.comp('V', xr, ym, xr, yt, '10∠90° V', '', pos='right', pol=1)
    f.comp('R', xr, yb, xr, ym, '1 Ω', '', pos='right')
    f.comp('L', xl, ym, xm, ym, 'j2 Ω', '', pos='top'); f.comp('C', xm, ym, xr, ym, '−j4 Ω', '', pos='top')
    for x, y in ((xl, yt), (xm, yt), (xr, yt), (xl, ym), (xm, ym), (xr, ym), (xl, yb), (xm, yb), (xr, yb)): f.dot(x, y)
    f.cur(520, 38, 470, 38, 'I_o', lpos=(0, -10))
    return f.svg('Circuit of question 2.06')


@fig('2.07', 'qb2_2_07', 'Four-branch network (low-resolution scan; values and polarities as read): $R_3=2.2$ k, $R_1=9.1$ k with $E_1=18$ V, $R_4=7.5$ k on top, $R_2=6.8$ k, and $E_2$ with $R_5=3.3$ k.')
def f207():
    f = Fig(860, 420)
    xs = [140, 300, 520, 740]
    yt, yb = 70, 340
    f.wire((xs[0], yt), (xs[1], yt)); f.comp('R', xs[1], yt, xs[2], yt, 'R_4', '7.5 kΩ', pos='top'); f.wire((xs[2], yt), (xs[3], yt)); f.wire((xs[0], yb), (xs[3], yb))
    f.comp('R', xs[0], yb, xs[0], yt, 'R_3', '2.2 kΩ', pos='left')
    stack(f, xs[1], yt, yb, [('R', 'R_1', '9.1 kΩ'), ('V', 'E_1', '18 V', 1)], pos='right', ys=[yt, 190, yb])
    f.comp('R', xs[2], yb, xs[2], yt, 'R_2', '6.8 kΩ', pos='right')
    stack(f, xs[3], yt, yb, [('V', 'E_2', '', 1), ('R', 'R_5', '3.3 kΩ')], pos='right', ys=[yt, 190, yb])
    f.comp('R', (xs[1] + xs[2]) / 2 - 80, 20, (xs[1] + xs[2]) / 2 + 80, 20, 'R_4', '7.5 kΩ', pos='top') if False else None
    for x in xs: f.dot(x, yt); f.dot(x, yb)
    f.gnd(xs[2], yb)
    return f.svg('Circuit of question 2.07')


@fig('2.08', 'qb2_2_08', 'Source $i_s$ with $20\\ \\Omega$ on the left; node with the $50\\ \\mu$F capacitor ($v_o$), the $40\\ \\Omega$ resistor, a $100$ mH inductor and the dependent current source $0.1\\,v_o$.')
def f208():
    f = Fig(860, 440)
    xa, xb, xc, xd = 130, 300, 520, 730
    yt, ym, yb = 50, 170, 360
    f.wire((xa, ym), (xc, ym)); f.wire((xa, yb), (xd, yb))
    f.comp('I', xa, yb, xa, ym, 'i_s', '', pos='left', pol=1)
    f.comp('R', xb, yb, xb, ym, '20 Ω', '', pos='left') if False else f.comp('R', xb, yb, xb, ym, '20 Ω', '', pos='right')
    f.comp('C', xc, yb, xc, ym, '50 µF', '', pos='right')
    f.comp('R', xc, ym, xd, ym, 'R', '40 Ω', pos='top')
    f.comp('L', xd, yb, xd, ym, '100 mH', '', pos='right')
    f.wire((xc, ym), (xc, yt)); f.wire((xd, ym), (xd, yt))
    f.comp('ID', xc, yt, xd, yt, '0.1 v_o', '', pos='top', pol=-1) if False else f.comp('ID', xd, yt, xc, yt, '0.1 v_o', '', pos='top', pol=1)
    for x, y in ((xc, ym), (xd, ym), (xb, ym), (xb, yb), (xc, yb), (xa, ym)): f.dot(x, y)
    f.gnd(xc, yb)
    f.text(xc - 26, 262, '+', 'l b', 'end'); f.text(xc - 26, 294, 'v_o', 'tv b', 'end'); f.text(xc - 26, 326, '−', 'l b', 'end')
    f.cur(xc + 28, ym - 22, xc + 80, ym - 22, 'i_o', lpos=(0, -10)) if False else f.cur(xc + 20, ym - 18, xc + 66, ym - 18, 'i_o', lpos=(0, -10))
    return f.svg('Circuit of question 2.08')


@fig('2.09', 'qb2_2_09', 'Two current sources: $I_1=3\\angle0^\\circ$ A and $I_2=5\\angle30^\\circ$ A; $5\\ \\Omega$ coil on top, $4\\ \\Omega$ resistor, $2\\ \\Omega$ capacitor.')
def f209():
    f = Fig(780, 380)
    xl, xa, xb, xr = 150, 290, 480, 650
    yt, yb = 60, 320
    f.wire((xl, yt), (xa, yt)); f.comp('L', xa, yt, xb, yt, 'X_L', '5 Ω', pos='top'); f.wire((xb, yt), (xr, yt))
    f.wire((xl, yb), (xr, yb))
    f.comp('I', xl, yb, xl, yt, 'I_1', '3∠0° A', pos='left', pol=1)
    f.comp('R', xa, yb, xa, yt, 'R', '4 Ω', pos='left')
    f.comp('C', xb, yb, xb, yt, 'X_C', '2 Ω', pos='left')
    f.comp('I', xr, yt, xr, yb, 'I_2', '5∠30° A', pos='right', pol=1)
    for x in (xa, xb): f.dot(x, yt); f.dot(x, yb)
    f.gnd(xa, yb)
    return f.svg('Circuit of question 2.09')


@fig('2.10', 'qb2_2_10', '$E=12\\angle0^\\circ$ V, $R_1=0.5$ k$\\Omega$, a $10$ k$\\Omega$ coil, $R_2=2$ k$\\Omega$, a $5$ k$\\Omega$ capacitor and a $4$ mA current source; $V_1$, $V_2$ are node voltages.')
def f210():
    c = Ckt(900, 300, x0=160, yt=70, yb=235)
    f = c.f
    c.src('AC', 'E', '12 V ∠0°', pos='left')
    c.ser('R', 'R_1', '0.5 kΩ', span=150)
    x1 = c.x
    c.shunt('L', 'X_L', '10 kΩ', adv=170)
    c.ser('R', 'R_2', '2 kΩ', span=150) if False else None
    c.gap(0)
    c.ser('R', 'R_2', '2 kΩ', span=150)
    x2 = c.x
    c.shunt('C', 'X_C', '5 kΩ', adv=130)
    c.shunt('I', 'I', '4 mA', adv=0)
    f.gnd(x1, 235)
    for x, l in ((x1, 'V_1'), (x2, 'V_2')):
        f.arrow(x - 26, 235, x - 26, 82, 'sv thin', 'fv', 8); f.text(x - 38, 160, l, 'tv b', 'end')
    return c.svg('Circuit of question 2.10')


@fig('2.11', 'qb2_2_11', '$E=30\\angle50^\\circ$ V with $5\\ \\Omega$; $X_L=6\\ \\Omega$ shunt; $X_C=4\\ \\Omega$ in series on top; $2\\ \\Omega$ shunt; current source $I_s$ (read as $0.04\\angle90^\\circ$ A).')
def f211():
    f = Fig(860, 400)
    xs = [150, 340, 540, 720]
    yt, yb = 70, 320
    f.wire((xs[0], yt), (xs[1], yt)); f.comp('C', xs[1], yt, xs[2], yt, 'X_C', '4 Ω', pos='top'); f.wire((xs[2], yt), (xs[3], yt))
    f.wire((xs[0], yb), (xs[3], yb))
    stack(f, xs[0], yt, yb, [('R', 'R', '5 Ω'), ('V', 'E', '30∠50° V', 1)], pos='left', ys=[yt, 170, yb])
    f.comp('L', xs[1], yb, xs[1], yt, 'X_L', '6 Ω', pos='left')
    f.comp('R', xs[2], yb, xs[2], yt, 'R', '2 Ω', pos='right')
    f.comp('I', xs[3], yb, xs[3], yt, 'I_s', '0.04∠90° A', pos='right', pol=1)
    for x in xs[1:3]: f.dot(x, yt); f.dot(x, yb)
    f.gnd(xs[1], yb)
    f.text(xs[1] + 14, yt - 12, 'V_1', 'tv b', 'start'); f.text(xs[2] + 14, yt - 12, 'V_2', 'tv b', 'start')
    return f.svg('Circuit of question 2.11')


@fig('2.12', 'qb2_2_12', 'Nodal network: $E=50\\angle120^\\circ$ V with $10\\ \\Omega$; an $8\\ \\Omega$ capacitor across a $4\\ \\Omega$ coil; $10\\ \\Omega$ and $2\\ \\Omega$ shunts; $I=0.8\\angle70^\\circ$ A (downward).')
def f212():
    f = Fig(880, 460)
    xn1, xa, xb, xn2 = 190, 360, 600, 780
    yt, ym, yb = 60, 170, 380
    f.wire((xn1, ym), (xa, ym)); f.comp('L', xa, ym, xb, ym, 'X_L', '4 Ω', pos='top'); f.wire((xb, ym), (xn2, ym))
    f.wire((xn1, ym), (xn1, yt)); f.comp('C', xn1, yt, xn2, yt, 'X_C', '8 Ω', pos='top'); f.wire((xn2, yt), (xn2, ym))
    f.wire((xn1, yb), (xn2, yb))
    stack(f, xn1, ym, yb, [('R', 'R_1', '10 Ω'), ('V', 'E', '50∠120° V', 1)], pos='left', ys=[ym, 270, yb])
    f.comp('R', xa, yb, xa, ym, 'R_2', '10 Ω', pos='left')
    f.comp('R', xb, yb, xb, ym, 'R_3', '2 Ω', pos='right')
    f.comp('I', xn2, ym, xn2, yb, 'I', '0.8∠70° A', pos='right', pol=1)
    for x, y in ((xn1, ym), (xa, ym), (xb, ym), (xn2, ym), (xa, yb), (xb, yb), (xn1, yb), (xn2, yb)): f.dot(x, y)
    f.gnd(xa, yb)
    f.text(xn1 - 14, ym - 12, 'V_1', 'tv b', 'end'); f.text(xa + 14, ym - 12, 'V_2', 'tv b', 'start') if False else None
    f.text(xa - 8, ym - 12, 'V_2', 'tv b', 'end'); f.text(xb + 12, ym - 12, 'V_3', 'tv b', 'start')
    return f.svg('Circuit of question 2.12')


@fig('2.13', 'qb2_2_13', 'Δ outer branches of $16\\ \\Omega$ (capacitor) with $12\\ \\Omega$ resistor, and a Y of three $3\\ \\Omega$ coils; $E=100\\angle0^\\circ$ V is applied at the top and the bottom-left corner.')
def f213():
    f = Fig(900, 540)
    T, L, R, O = (450, 60), (190, 440), (730, 440), (450, 290)
    def pt(a, b, t): return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    for a, b, n in ((T, L, 'TL'), (T, R, 'TR'), (L, R, 'LR')):
        m1, m2 = pt(a, b, 0.5), pt(a, b, 0.5)
        f.comp('C', *a, *pt(a, b, 0.5), '16 Ω' if False else '', '', pos='left' if n != 'TR' else 'right') if False else None
    f.comp('C', *T, *pt(T, L, 0.5), 'X_C', '16 Ω', pos='left'); f.comp('R', *pt(T, L, 0.5), *L, 'R', '12 Ω', pos='left')
    f.comp('C', *T, *pt(T, R, 0.5), 'X_C', '16 Ω', pos='right'); f.comp('R', *pt(T, R, 0.5), *R, 'R', '12 Ω', pos='right')
    f.comp('C', *L, *pt(L, R, 0.5), 'X_C', '16 Ω', pos='bottom'); f.comp('R', *pt(L, R, 0.5), *R, 'R', '12 Ω', pos='bottom')
    f.comp('L', *T, *O, 'X_L', '3 Ω', pos='right') if False else f.comp('L', *O, *T, 'X_L', '3 Ω', pos='right')
    f.comp('L', *O, *L, 'X_L', '3 Ω', pos='left') if False else f.comp('L', *L, *O, 'X_L', '3 Ω', pos='bottom')
    f.comp('L', *O, *R, 'X_L', '3 Ω', pos='bottom') if False else f.comp('L', *R, *O, 'X_L', '3 Ω', pos='bottom')
    for p in (T, L, R, O): f.dot(*p)
    f.wire(T, (130, 60)); f.wire((130, 440), L)
    f.AC(130, 440, 130, 60, 'E', '100 V ∠0°', pos='left')
    f.cur(120, 40, 220, 40, 'I', lpos=(0, -10)) if False else f.cur(180, 40, 260, 40, 'I', lpos=(0, -10))
    f.text(70, 470, '', 'l')
    return f.svg('Circuit of question 2.13')


@fig('2.14', 'qb2_2_14', 'Two source networks, each with open terminals: (a) $E=20\\angle20^\\circ$ V with $5.6\\ \\Omega$, $8.2\\ \\Omega$ coil and $2.2\\ \\Omega$; (b) $E=60\\angle30^\\circ$ V with $2\\ \\Omega\\parallel j5\\ \\Omega$ and a $5\\ \\Omega$ capacitor.')
def f214():
    f = Fig(1000, 330)
    # (a)
    xa, xe = 100, 440
    yt, yb = 80, 230
    f.comp('R', xa, yt, 210, yt, 'R_1', '5.6 Ω', pos='top') if False else None
    f.wire((xa, yt), (170, yt)); f.comp('R', 170, yt, 290, yt, 'R_1', '5.6 Ω', pos='top'); f.comp('L', 290, yt, 410, yt, 'X_L', '8.2 Ω', pos='top')
    f.wire((410, yt), (xe, yt)); f.terminal(xe, yt, '', 'top')
    f.comp('R', xa + 0, yb, 330, yb, 'R_2', '2.2 Ω', pos='bottom') if False else None
    f.wire((xa, yb), (210, yb)); f.comp('R', 210, yb, 330, yb, 'R_2', '2.2 Ω', pos='bottom'); f.wire((330, yb), (xe, yb)); f.terminal(xe, yb, '', 'bottom')
    f.AC(xa, yb, xa, yt, 'E', '20 V ∠20°', pos='left')
    f.text(xa + 22, yt + 40, '+', 'l b tv')
    f.text(xe - 150, 285, '(a)', 'l b ty') if False else f.text(270, 315, '(a)', 'l b ty')
    # (b)
    xb, xf = 620, 940
    f.wire((xb, yt), (680, yt)); 
    f.wire((680, yt), (680, 50)); f.wire((680, yt), (680, 110))
    f.wire((680, 50), (710, 50)); f.comp('R', 710, 50, 830, 50, 'R', '2 Ω', pos='top'); f.wire((830, 50), (860, 50))
    f.wire((680, 110), (710, 110)); f.comp('L', 710, 110, 830, 110, 'X_L', '5 Ω', pos='bottom'); f.wire((830, 110), (860, 110))
    f.wire((860, 50), (860, 110)); f.wire((860, yt), (xf, yt)); f.terminal(xf, yt, '', 'top')
    f.dot(680, yt); f.dot(860, yt)
    f.wire((xb, yb), (700, yb)); f.comp('C', 700, yb, 860, yb, 'X_C', '5 Ω', pos='bottom'); f.wire((860, yb), (xf, yb)); f.terminal(xf, yb, '', 'bottom')
    f.AC(xb, yb, xb, yt, 'E', '60 V ∠30°', pos='left')
    f.text(xb + 22, yt + 40, '+', 'l b tv')
    f.text(780, 315, '(b)', 'l b ty')
    return f.svg('Circuits of question 2.14')


@fig('2.15', 'qb2_2_15', 'Bridge network: $8\\ \\Omega$ capacitor and $4\\ \\Omega$ coil above, $8\\ \\Omega$ coil and $6\\ \\Omega$ capacitor below, $5\\ \\Omega$ resistor across; $E=120\\angle0^\\circ$ V.')
def f215():
    f = Fig(860, 480)
    A, B, C, D = (500, 60), (320, 240), (700, 240), (500, 420)
    f.comp('C', *A, *B, 'X_{C1}', '8 Ω', pos='left'); f.comp('L', *A, *C, 'X_{L1}', '4 Ω', pos='left')
    f.comp('R', *B, *C, 'R', '5 Ω', pos='top')
    f.comp('L', *B, *D, 'X_{L2}', '8 Ω', pos='left'); f.comp('C', *C, *D, 'X_{C2}', '6 Ω', pos='right')
    for p in (A, B, C, D): f.dot(*p)
    f.wire(A, (130, 60)); f.wire((130, 420), D)
    f.AC(130, 420, 130, 60, 'E', '120 V ∠0°', pos='left')
    f.terminal(200, 60, '', 'top'); f.terminal(200, 420, '', 'bottom')
    f.cur(230, 38, 300, 38, 'I', lpos=(0, -10))
    return f.svg('Circuit of question 2.15')


@fig('2.16', 'qb2_2_16', '$E_1=20\\angle30^\\circ$ V with $X_L=6\\ \\Omega$; current source $I_1=2\\angle0^\\circ$ A; $R=6\\ \\Omega$ in series with... $X_C=8\\ \\Omega$ on the right; $I$ flows through $R$.')
def f216():
    f = Fig(800, 400)
    xl, xm, xr = 170, 400, 650
    yt, yb = 70, 330
    f.wire((xl, yb), (xr, yb))
    f.wire((xl, yt), (230, yt)) if False else None
    f.comp('L', xl, yt, xm, yt, 'X_L', '6 Ω', pos='top'); f.comp('R', xm, yt, xr, yt, 'R', '6 Ω', pos='top')
    f.wire((xl, yt), (xl, 150)) if False else None
    f.comp('V', xl, yb, xl, yt, 'E_1', '20∠30° V', pos='left', pol=1)
    f.comp('I', xm, yb, xm, yt, 'I_1', '2∠0° A', pos='right', pol=1)
    f.comp('C', xr, yb, xr, yt, 'X_C', '8 Ω', pos='right')
    for x, y in ((xm, yt), (xm, yb), (xl, yt), (xr, yt)): f.dot(x, y)
    f.cur(520, 100, 580, 100, 'I', lpos=(0, 18))
    return f.svg('Circuit of question 2.16')


@fig('2.17', 'qb2_2_17', 'A $5$ mA current source with $R_1=2.2$ k$\\Omega$ ($I_1$), $R_2=3.3$ k$\\Omega$ on top, a $1.2$ k$\\Omega$ resistor in series with an 8 V source, and $R_3=4.7$ k$\\Omega$.')
def f217():
    f = Fig(860, 440)
    xs = [150, 320, 540, 730]
    yt, yb = 70, 350
    f.wire((xs[0], yt), (xs[1], yt)); f.comp('R', xs[1], yt, xs[2], yt, 'R_2', '3.3 kΩ', pos='top'); f.wire((xs[2], yt), (xs[3], yt))
    f.wire((xs[0], yb), (xs[3], yb))
    f.comp('I', xs[0], yb, xs[0], yt, 'I', '5 mA', pos='left', pol=1)
    f.comp('R', xs[1], yb, xs[1], yt, 'R_1', '2.2 kΩ', pos='right')
    stack(f, xs[2], yt, yb, [('R', 'R', '1.2 kΩ'), ('V', 'E', '8 V', 1)], pos='right', ys=[yt, 190, yb])
    f.comp('R', xs[3], yb, xs[3], yt, 'R_3', '4.7 kΩ', pos='right')
    for x in xs[1:]: f.dot(x, yt); f.dot(x, yb)
    f.gnd(xs[1], yb)
    f.cur(xs[1] + 28, 140, xs[1] + 28, 180, 'I_1', lpos=(14, 4)) if False else f.cur(xs[1] - 30, 120, xs[1] - 30, 160, 'I_1', lpos=(-14, 4))
    return f.svg('Circuit of question 2.17')


@fig('2.18', 'qb2_2_18', '$10\\cos4t$ V and $8$ V DC sources, $4\\ \\Omega$ and $2\\ \\Omega$ resistors, and a $1$ H inductor; $i_o$ is the inductor current (downward).')
def f218():
    f = Fig(800, 400)
    xl, xm, xr = 170, 420, 670
    yt, yb = 70, 330
    f.comp('R', xl, yt, xm, yt, 'R_1', '4 Ω', pos='top'); f.comp('R', xm, yt, xr, yt, 'R_2', '2 Ω', pos='top')
    f.wire((xl, yb), (xr, yb))
    f.comp('V', xl, yb, xl, yt, 'v_s', '10 cos 4t V', pos='left', pol=1)
    f.comp('L', xm, yt, xm, yb, 'L', '1 H', pos='right')
    f.comp('V', xr, yb, xr, yt, 'E', '8 V', pos='right', pol=1)
    for p in ((xm, yt), (xm, yb)): f.dot(*p)
    f.cur(xm - 30, 120, xm - 30, 170, 'i_o', lpos=(-14, 4))
    return f.svg('Circuit of question 2.18')


# ====================================================================== CATEGORY 3: AC power and power factor
def pfc_fig(P, Q1, Q2, pu='W', qu='var', su='VA', w=700, h=380, title=''):
    """power-factor correction: S1 -> S2 by a capacitor Qc = Q1 - Q2 (all drawn at one scale)."""
    S1, S2 = math.hypot(P, Q1), math.hypot(P, Q2)
    f = Fig(w, h)
    if title: f.text(w / 2, 26, title, 'l b ty')
    k = min((w - 380) / P, (h - 120) / Q1)
    ox, oy = 150, h - 60
    xp = ox + P * k
    y1, y2 = oy - Q1 * k, oy - Q2 * k
    f.arrow(ox, oy, xp, oy, 'sg', 'fg', 10)
    f.arrow(xp, oy, xp, y1, 'sv', 'fv', 10) if False else f.line(xp, oy, xp, y1, 'ax')
    f.arrow(ox, oy, xp, y1, 'sr', 'fr', 10)
    f.arrow(ox, oy, xp, y2, 'sy', 'fy', 10)
    f.arrow(xp + 26, y2, xp + 26, y1, 'sg', 'fg', 10) if False else f.arrow(xp + 30, y1, xp + 30, y2, 'sp', 'fp', 10)
    f.text((ox + xp) / 2, oy + 22, f'P = {P:,.0f} {pu}'.replace(',', ''), 'tg b')
    f.text(xp + 44, (y1 + y2) / 2 + 5, f'Q_c = {Q1 - Q2:,.0f} {qu}'.replace(',', ''), 'tp b', 'start')
    f.text(xp + 12, (oy + y2) / 2 + 40, f'Q_2 = {Q2:,.0f} {qu}'.replace(',', ''), 'ty b', 'start')
    f.text(xp - 12, y1 - 10, f'Q_1 = {Q1:,.0f} {qu}'.replace(',', ''), 'tr b', 'end')
    th1, th2 = math.degrees(math.atan2(Q1, P)), math.degrees(math.atan2(Q2, P))
    f.text(ox - 10, oy - 30, f'θ_1 = {th1:.2f}° (before)', 'tr b', 'end')
    f.text(ox - 10, oy - 8, f'θ_2 = {th2:.2f}° (after)', 'ty b', 'end')
    f.text(ox + 118, oy - 44, f'θ_2 = {th2:.2f}°', 'ty b', 'start') if False else None
    f.text(ox + (xp - ox) * 0.45, y1 + (oy - y1) * 0.55 - 12, f'S_1 = {S1:,.0f} {su}'.replace(',', ''), 'tr b', 'end')
    f.text(ox + (xp - ox) * 0.34, y2 + (oy - y2) * 0.35 + 26, f'S_2 = {S2:,.0f} {su}'.replace(',', ''), 'ty b', 'start') if False else f.text(ox + (xp - ox) * 0.34 + 40, y2 + (oy - y2) * 0.35 + 30, f'S_2 = {S2:,.0f} {su}'.replace(',', ''), 'ty b', 'start')
    return f


def _vals3():
    out = {}
    out['3.01'] = (600, -800, 1000)
    return out


@fig('3.01', 'qb2_3_01', 'Series loop for questions 3.01 and 3.03: $E=100\\angle0^\\circ$ V, $R=6\\ \\Omega$, $X_L=7\\ \\Omega$, $X_C=15\\ \\Omega$.')
def f301():
    c = sw_loop(('AC', 'E', '100 V ∠0°'), [('R', 'R', '6 Ω'), ('L', 'X_L', '7 Ω'), ('C', 'X_C', '15 Ω')], gap_end=60)
    c.f.cur(c.x0_cur if hasattr(c, 'x0_cur') else 200, 48, 280, 48, 'I', lpos=(0, -10)) if False else c.f.cur(162, 50, 205, 50, 'I', lpos=(0, -10)); c.f.text(176, 150, '+', 'l b tv')
    return c.svg('Circuit of questions 3.01 and 3.03')


fig('3.03', 'qb2_3_03', 'The same series loop as 3.01: $E=100\\angle0^\\circ$ V, $R=6\\ \\Omega$, $X_L=7\\ \\Omega$, $X_C=15\\ \\Omega$.')(f301)


@fig('3.01', 'qb2_3_01t', 'Power triangle: $P=600$ W, $Q=800$ var (capacitive), $S=1000$ VA, $\\mathrm{pf}=0.6$ leading.')
def f301t():
    f = tri_fig(600, -800, 1000, 'P = 600 W', 'Q = 800 var (C)', 'S = 1000 VA', 'θ = −53.13°', title='Power triangle')
    return f.svg('Power triangle')


fig('3.03', 'qb2_3_03t', 'Power triangle: $P=600$ W, $Q=800$ var (capacitive), $S=1000$ VA.')(f301t)


@fig('3.02', 'qb2_3_02', '$E=60\\angle30^\\circ$ V across a $20\\ \\Omega$ resistor, a box load (600 var inductive, 400 W) and a $10\\ \\Omega$ coil.')
def f302():
    f = Fig(780, 320)
    xl, x1, x2, x3 = 150, 330, 500, 680
    yt, yb = 60, 260
    f.wire((xl, yt), (x3, yt)); f.wire((xl, yb), (x3, yb))
    f.AC(xl, yb, xl, yt, 'E', '60 V ∠30°', pos='left'); f.text(xl + 26, (yt + yb) / 2 - 24, '+', 'l b tv')
    f.comp('R', x1, yb, x1, yt, 'R', '20 Ω', pos='left')
    f.wire((x2, yt), (x2, 120)); f.wire((x2, 200), (x2, yb))
    f.rect(x2 - 60, 120, 120, 80, 'bx')
    f.text(x2, 152, '600 var (L)', 'l b'); f.text(x2, 178, '400 W', 'l b')
    f.comp('L', x3, yb, x3, yt, 'X_L', '10 Ω', pos='right')
    for x in (x1, x2): f.dot(x, yt); f.dot(x, yb)
    f.cur(xl + 12, yt - 18, xl + 62, yt - 18, 'I_s', lpos=(0, -10))
    return f.svg('Circuit of question 3.02')


def _tot(rows):
    P = sum(r[0] for r in rows); Q = sum(r[1] for r in rows)
    return P, Q, math.hypot(P, Q)


@fig('3.02', 'qb2_3_02t', 'Total power triangle for 3.02: $P=580$ W, $Q=960$ var (inductive).')
def f302t():
    P = 60 ** 2 / 20 + 400
    Q = 600 + 60 ** 2 / 10
    S = math.hypot(P, Q)
    th = math.degrees(math.atan2(Q, P))
    f = tri_fig(P, Q, S, f'P_T = {P:.0f} W', f'Q_T = {Q:.0f} var (L)', f'S_T = {S:.1f} VA', f'θ = {th:.2f}°', title='Total power triangle')
    return f.svg('Power triangle')


@fig('3.04', 'qb2_3_04', 'Four loads in parallel across $E=50\\angle60^\\circ$ V: Load 1 (100 var L, 200 W), Load 2 (100 var L, 200 W), Load 3 (200 var C, 0 W), Load 4 (200 var C, 100 W).')
def f304():
    f = Fig(900, 340)
    xl = 120
    xs = [290, 450, 610, 770]
    yt, yb = 60, 290
    f.wire((xl, yt), (xs[-1], yt)); f.wire((xl, yb), (xs[-1], yb))
    f.AC(xl, yb, xl, yt, 'E', '50 V ∠60°', pos='left'); f.text(xl + 26, (yt + yb) / 2 - 24, '+', 'l b tv')
    loads = [('Load 1', '100 var (L)', '200 W'), ('Load 2', '100 var (L)', '200 W'), ('Load 3', '200 var (C)', '0 W'), ('Load 4', '200 var (C)', '100 W')]
    for x, (n, q, p) in zip(xs, loads):
        f.wire((x, yt), (x, 130)); f.wire((x, 220), (x, yb))
        f.rect(x - 62, 130, 124, 90, 'bx')
        f.text(x, 158, n, 'l b ty'); f.text(x, 182, q, 'l b'); f.text(x, 204, p, 'l b')
        f.dot(x, yt); f.dot(x, yb)
    f.cur(xl + 14, yt - 16, xl + 64, yt - 16, 'I_s', lpos=(0, -10))
    return f.svg('Circuit of question 3.04')


@fig('3.04', 'qb2_3_04t', 'Total power triangle for 3.04: $P=500$ W, $Q=200$ var (capacitive), $S=538.5$ VA.')
def f304t():
    P, Q = 500, -200
    S = math.hypot(P, Q)
    f = tri_fig(P, Q, S, 'P_T = 500 W', 'Q_T = 200 var (C)', f'S_T = {S:.1f} VA', f'θ = {math.degrees(math.atan2(Q, P)):.2f}°', title='Total power triangle')
    return f.svg('Power triangle')


def _sys305():
    p_bulb = 12 * 60.0
    p_heat = 6400.0
    p_mot = 5 * 746 / 0.82
    th = math.acos(0.72)
    q_mot = p_mot * math.tan(th)
    z = complex(9, -12); i = 208 / abs(z)
    p_cap = i ** 2 * 9; q_cap = -i ** 2 * 12
    return [(p_bulb, 0), (p_heat, 0), (p_mot, q_mot), (p_cap, q_cap)]


@fig('3.05', 'qb2_3_05', 'Parallel system on $E=208\\angle0^\\circ$ V: twelve 60 W bulbs, a 6.4 kW heater, a 5 hp motor ($\\eta=82\\%$, pf 0.72 lagging) and a capacitive load of $9\\ \\Omega$ in series with $X_C=12\\ \\Omega$.')
def f305():
    f = Fig(960, 360)
    xl = 120
    xs = [270, 430, 600, 800]
    yt, yb = 60, 300
    f.wire((xl, yt), (xs[-1], yt)); f.wire((xl, yb), (xs[-1], yb))
    f.AC(xl, yb, xl, yt, 'E', '208 V ∠0°', pos='left'); f.text(xl + 26, (yt + yb) / 2 - 24, '+', 'l b tv')
    f.comp('LAMP', xs[0], yb, xs[0], yt, '12 bulbs', '60 W each', pos='right')
    f.comp('R', xs[1], yb, xs[1], yt, 'Heater', '6.4 kW', pos='right')
    f.wire((xs[2], yt), (xs[2], 130)); f.wire((xs[2], 220), (xs[2], yb))
    f.rect(xs[2] - 58, 130, 116, 90, 'bx')
    f.text(xs[2], 156, 'Motor', 'l b ty'); f.text(xs[2], 180, '5 hp, η = 82%', 'l s'); f.text(xs[2], 202, 'pf 0.72 lagging', 'l s')
    stack(f, xs[3], yt, yb, [('R', 'R', '9 Ω'), ('C', 'X_C', '12 Ω')], pos='right')
    for x in xs: f.dot(x, yt); f.dot(x, yb)
    f.cur(xl + 14, yt - 16, xl + 64, yt - 16, 'I_s', lpos=(0, -10))
    return f.svg('Circuit of question 3.05')


@fig('3.05', 'qb2_3_05t', 'Total power triangle of the system in 3.05 (computed from the branch values).')
def f305t():
    rows = _sys305()
    P, Q, S = _tot(rows)
    f = tri_fig(P, Q, S, f'P_T = {P:.0f} W', f'Q_T = {abs(Q):.0f} var ({"L" if Q > 0 else "C"})', f'S_T = {S:.0f} VA', f'θ = {math.degrees(math.atan2(Q, P)):.2f}°', title='Total power triangle')
    return f.svg('Power triangle')


@fig('3.06', 'qb2_3_06', 'Phasors for the load of 3.06: $V=120\\angle-20^\\circ$ V and $I=4\\angle10^\\circ$ A; the current leads, so the load is $R$ in series with a capacitor.')
def f306():
    f = phasor_star([(120, -20, 'V = 120∠−20°', 3), (4 * 30, 10, 'I = 4∠10° A (scaled)', 5)], title='Voltage and current phasors (peak)')
    return f.svg('Phasors')


@fig('3.06', 'qb2_3_06z', 'Impedance triangle: $Z=30\\angle-30^\\circ\\ \\Omega=25.98-j15\\ \\Omega$.')
def f306z():
    f = tri_fig(25.98, -15, 30, 'R = 25.98 Ω', 'X_C = 15 Ω', '|Z| = 30 Ω', 'θ = −30°', title='Impedance triangle')
    return f.svg('Impedance triangle')


@fig('3.07', 'qb2_3_07', 'Power triangles before and after correction ($P=8876$ W; pf $0.7\\rightarrow0.9$ lagging); the capacitor supplies $Q_c$.')
def f307():
    P = 400 * 31.7 * 0.7
    Q1 = P * math.tan(math.acos(0.7)); Q2 = P * math.tan(math.acos(0.9))
    return pfc_fig(P, Q1, Q2, title='Power-factor correction').svg('Power triangles')


@fig('3.07', 'qb2_3_07p', 'Currents before and after correction: $I_M=31.7\\angle-45.57^\\circ$ A, new line current $24.65\\angle-25.84^\\circ$ A and $I_C$ at $+90^\\circ$.')
def f307p():
    V = 400
    P = V * 31.7 * 0.7
    I2 = P / (V * 0.9)
    Ic = 31.7 * math.sin(math.acos(0.7)) - I2 * math.sin(math.acos(0.9))
    f = phasor_star([(V / 10.0, 0, 'V = 400 V (ref, ÷10)', 3), (31.7, -45.57, 'I_M = 31.7 A', 5), (I2, -25.84, f'I = {I2:.2f} A', 1), (Ic, 90, f'I_C = {Ic:.2f} A', 2)], title='Phasor diagram before and after correction')
    return f.svg('Phasors')


@fig('3.08', 'qb2_3_08', 'Power triangles for 3.08: $P=50$ kW, pf $0.6\\rightarrow0.9$ lagging.')
def f308():
    P = 50.0
    Q1 = P * math.tan(math.acos(0.6)); Q2 = P * math.tan(math.acos(0.9))
    return pfc_fig(P, Q1, Q2, 'kW', 'kvar', 'kVA', title='Power-factor correction').svg('Power triangles')


@fig('3.09', 'qb2_3_09', 'Impedance triangle: $Z=3.2+j2.4\\ \\Omega$ ($|Z|=4\\ \\Omega$, $\\theta=36.87^\\circ$).')
def f309():
    return tri_fig(3.2, 2.4, 4, 'R = 3.2 Ω', 'X_L = 2.4 Ω', '|Z| = 4 Ω', 'θ = 36.87°', title='Impedance triangle').svg('Impedance triangle')


@fig('3.10', 'qb2_3_10', 'Phasors for 3.10: $v=50\\sin(\\omega t+10^\\circ)$ V and $i=40\\sin(\\omega t-50^\\circ)$ A (lagging by $60^\\circ$).')
def f310():
    f = phasor_star([(50, 10, 'V_m = 50∠10°', 3), (40, -50, 'I_m = 40∠−50°', 5)], title='Voltage and current phasors (peak)')
    return f.svg('Phasors')


@fig('3.11', 'qb2_3_11', 'Power triangle of the 15 hp motor load, and the capacitor that brings the power factor to unity.')
def f311():
    P = 15 * 746 / 0.95
    S = P / 0.6
    Q = math.sqrt(S ** 2 - P ** 2)
    f = tri_fig(P, Q, S, f'P = {P:.0f} W', f'Q = {Q:.0f} var (L)', f'S = {S:.0f} VA', f'θ = {math.degrees(math.acos(0.6)):.2f}°', title='Load power triangle')
    return f.svg('Power triangle')


@fig('3.11', 'qb2_3_11c', 'Correction to unity: the capacitor supplies $Q_C$ equal to the load $Q$, leaving $S=P$.')
def f311c():
    P = 15 * 746 / 0.95
    Q = P / 0.6 * 0.8
    return pfc_fig(P, Q, 0.001 * P, title='Correction to unity pf').svg('Power triangles')


@fig('3.T1', 'qb2_3_t1', 'Power-factor correction: a parallel capacitor supplies the reactive power $Q_C$, so the supply sees a smaller $S$ and a smaller current for the same $P$.')
def f3t1():
    P, Q1 = 100.0, 100.0
    return pfc_fig(P, Q1, 30.0, 'W', 'var', 'VA', title='Before: S_1;  after: S_2').svg('Power triangles')


# ====================================================================== CATEGORY 4: three-phase
def edge(f, p, q, items, pos='right', dots=True):
    """series chain of parts along the straight line p->q (items = [(kind,label,value)])."""
    n = len(items)
    pts = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n + 1)]
    for i, it in enumerate(items):
        f.comp(it[0], *pts[i], *pts[i + 1], it[1], it[2], pos=pos)
    if dots:
        for pt in pts[1:-1]: f.dot(*pt)
    return pts


def three_phase(gen='Y', load='Y', e_lab=('', '', ''), line_z=None, load_z=None, load_lab='', neutral=False, ncur='', w=1060, h=540, node_lab=True, gen_lab_extra=''):
    f = Fig(w, h)
    N, A, B, C = (250, 270), (250, 80), (370, 390), (130, 390)
    yA, yB, yC = 80, 430, 480
    # generator (Y)
    f.comp('AC', *N, *A, e_lab[0], '', pos='left')
    f.comp('AC', *N, *B, e_lab[1], '', pos='right')
    f.comp('AC', *N, *C, e_lab[2], '', pos='left')
    for p in (N, A, B, C): f.dot(*p)
    f.text(A[0] + 14, A[1] - 8, 'A', 'l b ty', 'start'); f.text(B[0] + 14, B[1] + 18, 'B', 'l b ty', 'start'); f.text(C[0] - 14, C[1] + 18, 'C', 'l b ty', 'end')
    f.text(N[0] + 14, N[1] - 8, 'N', 'l b ty', 'start')
    xl = 800
    # lines
    xz = 520
    f.wire(B, (B[0], yB)); f.wire(C, (C[0], yC))
    if load == 'Y':
        n = (xl, 270); a, b, c = (xl, 80), (xl + 110, 390), (xl - 110, 390)
    else:
        a, b, c = (xl, 130), (xl + 120, 400), (xl - 120, 400)
    rails = [(A, a, yA), (B, b, yB), (C, c, yC)]
    for k, (src, dst, y) in enumerate(rails):
        x0 = src[0] if k == 0 else src[0]
        if line_z:
            f.wire((src[0], y), (xz - 60, y)); f.comp('Z', xz - 60, y, xz + 60, y, f'Z_{"ABC"[k]}', line_z, pos='top' if k < 2 else 'bottom')
            f.wire((xz + 60, y), (dst[0], y))
        else:
            f.wire((src[0], y), (dst[0], y))
        if k == 0:
            f.wire((dst[0], y), dst)
        else:
            f.wire((dst[0], y), dst)
    f.cur(300, yA - 20, 360, yA - 20, 'I_{A}', lpos=(0, -10)) if False else f.cur(330, yA - 22, 390, yA - 22, 'I_A', lpos=(0, -10))
    f.cur(400, yB + 22, 460, yB + 22, 'I_B', lpos=(0, 18)) if False else None
    f.text(330, yB - 8, '', 's')
    # loads
    if load == 'Y':
        edge(f, n, a, load_z, 'right'); edge(f, n, b, load_z, 'right'); edge(f, n, c, load_z, 'left')
        f.dot(*n); f.text(n[0] + 14, n[1] - 8, 'n', 'l b ty', 'start')
        for p, s, dx, dy, an in ((a, 'a', 14, -8, 'start'), (b, 'b', 14, 18, 'start'), (c, 'c', -14, 18, 'end')):
            f.dot(*p); f.text(p[0] + dx, p[1] + dy, s, 'l b ty', an)
        if neutral:
            f.wire(N, (N[0] + 0, N[1])); f.wire((N[0], N[1]), (n[0], n[1]))
            f.cur(430, N[1] - 22, 500, N[1] - 22, 'I_N', lpos=(0, -10)) if False else f.cur(500, N[1] - 20, 570, N[1] - 20, ncur or 'I_N', lpos=(0, -10))
    else:
        edge(f, a, b, load_z, 'right'); edge(f, b, c, load_z, 'bottom'); edge(f, c, a, load_z, 'left')
        for p, s, dx, dy, an in ((a, 'a', 14, -8, 'start'), (b, 'b', 14, 18, 'start'), (c, 'c', -14, 18, 'end')):
            f.dot(*p); f.text(p[0] + dx, p[1] + dy, s, 'l b ty', an)
    if load_lab: f.text(xl, h - 18, load_lab, 'l b')
    if gen_lab_extra: f.text(250, h - 18, gen_lab_extra, 'l b')
    return f


@fig('4.01', 'qb2_4_01', 'Y-connected generator ($E_{AB}=150\\angle0^\\circ$ V, sequence ABC) feeding a balanced Δ load of $R=6\\ \\Omega$ in series with $X_L=8\\ \\Omega$ per phase.')
def f401():
    f = three_phase('Y', 'D', ('E_{AN}', 'E_{BN}', 'E_{CN}'), None, [('R', 'R', '6 Ω'), ('L', 'X_L', '8 Ω')], load_lab='Δ load: 6 Ω + j8 Ω per phase', gen_lab_extra='Y generator, ABC, line voltage 150 V')
    return f.svg('Circuit of question 4.01')


@fig('4.01', 'qb2_4_01p', 'Line voltages of an ABC sequence: $E_{AB}=150\\angle0^\\circ$, $E_{BC}=150\\angle-120^\\circ$ ($\\theta_2$), $E_{CA}=150\\angle+120^\\circ$ ($\\theta_3$).')
def f401p():
    return phasor_star([(150, 0, 'E_{AB} = 150∠0°', 3), (150, -120, 'E_{BC} = 150∠θ₂ = −120°'.replace('₂', '_2'), 3), (150, 120, 'E_{CA} = 150∠θ₃ = 120°'.replace('₃', '_3'), 3)], title='ABC sequence').svg('Phasors')


@fig('4.02', 'qb2_4_02', 'Y–Y system, sequence ABC: phase voltages $120\\angle0^\\circ$, $120\\angle\\theta_2$, $120\\angle\\theta_3$ V; a $20\\ \\Omega$ resistor in each load phase; the neutrals are joined.')
def f402():
    f = three_phase('Y', 'Y', ('120 V ∠0°', '120 V ∠θ_2', '120 V ∠θ_3'), None, [('R', 'R', '20 Ω')], neutral=True, load_lab='20 Ω per phase')
    return f.svg('Circuit of question 4.02')


@fig('4.02', 'qb2_4_02p', 'Phase and line voltages for ABC: phase voltages $120\\angle0^\\circ, -120^\\circ, +120^\\circ$ V and the line voltage $E_{AB}=207.8\\angle30^\\circ$ V.')
def f402p():
    return phasor_star([(120, 0, 'V_{AN} = 120∠0°', 3), (120, -120, 'V_{BN} = 120∠−120°', 3), (120, 120, 'V_{CN} = 120∠120°', 3), (207.8, 30, 'V_{AB} = 207.8∠30°', 4)], title='Phase and line voltages, sequence ABC', rmax=207.8).svg('Phasors')


@fig('4.03', 'qb2_4_03', 'Balanced Y generator (240 V phase), line impedance $1+j2\\ \\Omega$ per line, Δ load of $60+j30\\ \\Omega$ per phase.')
def f403():
    f = three_phase('Y', 'D', ('240 V ∠0°', '240 V ∠−120°', '240 V ∠120°'), '1 + j2 Ω', [('Z', 'Z_Δ', '60 + j30 Ω')], load_lab='Δ load: 60 + j30 Ω per phase')
    return f.svg('Circuit of question 4.03')


@fig('4.04', 'qb2_4_04', 'Y–Y system with a neutral wire: $E_{AN}=120\\angle0^\\circ$ V, sequence ABC; each load phase is $3\\ \\Omega$ in series with $X_L=4\\ \\Omega$.')
def f404():
    f = three_phase('Y', 'Y', ('E_{AN} = 120 V ∠0°', 'E_{BN} = 120 V ∠θ_2', 'E_{CN} = 120 V ∠θ_3'), None, [('R', 'R', '3 Ω'), ('L', 'X_L', '4 Ω')], neutral=True, ncur='I_N', load_lab='Balanced load: 3 Ω + j4 Ω per phase')
    return f.svg('Circuit of question 4.04')


@fig('4.04', 'qb2_4_04p', 'Balanced line currents: $24\\angle-53.13^\\circ$, $24\\angle-173.13^\\circ$, $24\\angle66.87^\\circ$ A, $120$ V phase voltages; they sum to zero so $I_N=0$.')
def f404p():
    return phasor_star([(120, 0, 'V_{AN}', 3), (120, -120, 'V_{BN}', 3), (120, 120, 'V_{CN}', 3), (96, -53.13, 'I_a = 24 A', 5), (96, -173.13, 'I_b', 5), (96, 66.87, 'I_c', 5)], title='Phase voltages and line currents (currents ×4)', rmax=120).svg('Phasors')


@fig('4.05', 'qb2_4_05', 'Y–Δ system, sequence ABC, $E_{AB}=208\\angle0^\\circ$ V; each Δ branch is $22\\ \\Omega$.')
def f405():
    f = three_phase('Y', 'D', ('E_{AN}', 'E_{BN}', 'E_{CN}'), None, [('R', 'R', '22 Ω')], load_lab='Δ load: 22 Ω per phase', gen_lab_extra='E_{AB} = 208 V ∠0°, E_{BC} = 208 V ∠θ_2, E_{CA} = 208 V ∠θ_3')
    return f.svg('Circuit of question 4.05')


@fig('4.05', 'qb2_4_05p', 'Phase currents in the Δ: $I_{ab}=9.45\\angle0^\\circ$ A and the line current $I_A=16.4\\angle-30^\\circ$ A ($\\sqrt3$ larger, $30^\\circ$ behind).')
def f405p():
    Ip = 208 / 22.0
    return phasor_star([(Ip, 0, 'I_{ab} = 9.45 A', 5), (Ip, -120, 'I_{bc}', 5), (Ip, 120, 'I_{ca}', 5), (Ip * math.sqrt(3), -30, 'I_A = 16.4 A ∠−30°', 4)], title='Δ phase currents and a line current', rmax=Ip * math.sqrt(3)).svg('Phasors')


@fig('4.06', 'qb2_4_06', 'Three-wire Y–Y system: source phases $110\\angle0^\\circ$, $110\\angle-120^\\circ$, $110\\angle-240^\\circ$ V; line impedance $5-j2\\ \\Omega$ (the $a$-line value is scribbled in the scan) and load $10+j8\\ \\Omega$ per phase.')
def f406():
    f = three_phase('Y', 'Y', ('110 V ∠0°', '110 V ∠−120°', '110 V ∠−240°'), '5 − j2 Ω', [('Z', 'Z_L', '')], load_lab='Z_L = 10 + j8 Ω per phase (no neutral wire)')
    return f.svg('Circuit of question 4.06')


@fig('4.T2', 'qb2_4_t2', 'Phasor proof: $V_{AB}=V_{AN}-V_{BN}$ is the sum of $V_{AN}$ and $-V_{BN}$, which are $60^\\circ$ apart, so $|V_{AB}|=\\sqrt3\\,V_p$.')
def f4t2():
    return phasor_star([(1, 0, 'V_{AN}', 3), (1, -120, 'V_{BN}', 3), (1, 60, '−V_{BN}', 1), (1.732, 30, 'V_{AB} = √3 V_p', 4)], title='Line voltage of a Y generator', rmax=1.732).svg('Phasors')


@fig('4.T1', 'qb2_4_t1', 'The three phase voltages of a balanced system: equal in size and $120^\\circ$ apart, so the instantaneous power is constant.')
def f4t1():
    f = Fig(780, 320)
    ax = Axes(f, 70, 40, 640, 220, 0, 360, -1.3, 1.3)
    ax.frame(grid_x=[120, 240], xlabel='ωt')
    ax.xticks([(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    ax.curve(lambda t: math.sin(math.radians(t)), 'sv'); ax.curve(lambda t: math.sin(math.radians(t - 120)), 'si'); ax.curve(lambda t: math.sin(math.radians(t + 120)), 'sg')
    f.text(160, 52, 'v_A', 'tv b'); f.text(260, 52, 'v_B', 'ti b'); f.text(70 + 640 * 0.2, 280, 'v_C', 'tg b') if False else f.text(540, 52, 'v_C', 'tg b')
    f.text(390, 300, 'v_A + v_B + v_C = 0 at every instant', 's m')
    return f.svg('Three-phase waveforms')


# ====================================================================== CATEGORY 5: sinusoids and phasors
def _sd(fn_deg):
    return lambda t: fn_deg(math.radians(t))


def wpanel(f, x, y, w, h, curves, amp, xmin=-180, xmax=360, ylab='', title='', yt=None, xt=None, grid=None):
    ax = Axes(f, x, y, w, h, xmin, xmax, -amp * 1.25, amp * 1.25)
    ax.frame(grid_x=grid or [], xlabel='', ylabel='')
    f.text(x + w + 12, ax.Y(0) + 4, 'ωt', 's m', 'start')
    f.text(ax.X(0), y - 16, ylab, 's m')
    # x tick labels: in a row under the plot, with a faint guide up to the axis
    for v, lab in (xt or [(-180, '−180°'), (-90, '−90°'), (90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')]):
        f.line(ax.X(v), ax.Y(0) - 3, ax.X(v), ax.Y(0) + 3, 'ax')
        f.line(ax.X(v), ax.Y(0) + 3, ax.X(v), y + h + 4, 'gr')
        f.text(ax.X(v), y + h + 18, lab, 's m')
    # y tick labels: in a column at the left edge of the plot
    for v, lab in (yt or [(amp, f'{amp:g}'), (-amp, f'−{amp:g}')]):
        f.line(ax.X(0) - 3, ax.Y(v), ax.X(0) + 3, ax.Y(v), 'ax')
        f.text(x - 8, ax.Y(v) + 4, lab, 's m', 'end')
    for fn, cls in curves:
        ax.curve(_sd(fn), cls, n=300)
    if title: f.text(x + w / 2, y - 22, title, 'l b ty')
    return ax


def sinus(amp, ph, kind='sin'):
    if kind == 'sin':
        return lambda r: amp * math.sin(r + math.radians(ph))
    return lambda r: amp * math.cos(r + math.radians(ph))


@fig('5.01', 'qb2_5_01', 'The two waveforms of 5.01 redrawn: (a) $v=0.01\\sin(\\omega t-100^\\circ)$ V, $f=40$ Hz; (b) $i=2\\sin(\\omega t+135^\\circ)$ mA, $f=10$ kHz.')
def f501():
    f = Fig(1000, 320)
    ax = wpanel(f, 70, 60, 380, 200, [(sinus(0.01, -100), 'sv')], 0.01, -180, 360, 'v (V)', '(a) f = 40 Hz', yt=[(0.01, '0.01'), (-0.01, '−0.01')], xt=[(100, '100°'), (280, '280°')])
    ax.hline(0.01, 'sm dash'); ax.dim(0, -0.0125, 100, -0.0125, '100°', dy=-8)
    ax2 = wpanel(f, 570, 60, 380, 200, [(sinus(2, 135), 'si')], 2, -180, 360, 'i (mA)', '(b) f = 10 kHz', yt=[(2, '2'), (-2, '−2')], xt=[(-135, '−135°'), (45, '45°')])
    ax2.hline(2, 'sm dash'); ax2.dim(-135, -2.5, 0, -2.5, '3π/4', dy=-8)
    return f.svg('Waveforms of question 5.01')


@fig('5.04', 'qb2_5_04', 'Waveforms of 5.04: (a) $v=25\\sin(\\omega t+30^\\circ)$ V, $f=60$ Hz; (b) $i=-3\\sin(\\omega t+120^\\circ)$ mA, $f=1000$ Hz.')
def f504():
    f = Fig(1000, 320)
    ax = wpanel(f, 70, 60, 380, 200, [(sinus(25, 30), 'sv')], 25, -180, 360, 'v (V)', '(a) f = 60 Hz', yt=[(25, '25'), (-25, '−25')], xt=[(-30, '−30°'), (150, '150°'), (330, '330°')])
    ax2 = wpanel(f, 570, 60, 380, 200, [(sinus(-3, 120), 'si')], 3, -180, 360, 'i (mA)', '(b) f = 1000 Hz', yt=[(3, '3'), (-3, '−3')], xt=[(-120, '−120°'), (60, '60°'), (240, '240°')])
    return f.svg('Waveforms of question 5.04')


@fig('5.02', 'qb2_5_02', '$i=13\\cos2t+5\\sin2t=13.93\\cos(2t-21.04^\\circ)$ A and $v=15\\cos(2t-11.8^\\circ)$ V: $v$ leads $i$ by $9.24^\\circ$.')
def f502():
    f = Fig(820, 320)
    wpanel(f, 70, 60, 640, 200, [(sinus(13.93, -21.04, 'cos'), 'si'), (sinus(15, -11.8, 'cos'), 'sv')], 15, -90, 360, 'amplitude', 'Waveforms (ωt = 2t in radians)', yt=[(15, '15'), (-15, '−15')], xt=[(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    f.text(600, 88, 'v(t)', 'tv b'); f.text(660, 88, 'i(t)', 'ti b')
    return f.svg('Waveforms of question 5.02')


@fig('5.02', 'qb2_5_02p', 'Phasors for 5.02: $V=15\\angle-11.8^\\circ$ and $I=13.93\\angle-21.04^\\circ$ (peak values).')
def f502p():
    return phasor_star([(15, -11.8, 'V = 15∠−11.8°', 3), (13.93, -21.04, 'I = 13.93∠−21.04°', 5)], title='v leads i by 9.24°').svg('Phasors')


@fig('5.03', 'qb2_5_03', '(i) $v=2\\sin(\\omega t+60^\\circ)$ and $i=5\\sin(\\omega t+60^\\circ)$ are in phase. (ii) $v=4\\sin\\omega t$ and $i=2\\sin(\\omega t-170^\\circ)$: $i$ lags $v$ by $170^\\circ$ (equivalently leads by $190^\\circ$).')
def f503():
    f = Fig(1060, 320)
    wpanel(f, 70, 60, 400, 200, [(sinus(2, 60), 'sv'), (sinus(5, 60), 'si')], 5, -90, 360, '', '(i) in phase', yt=[(5, '5'), (-5, '−5')], xt=[(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    wpanel(f, 600, 60, 400, 200, [(sinus(4, 0), 'sv'), (sinus(2, -170), 'si')], 4, -90, 360, '', '(ii) i lags v by 170°', yt=[(4, '4'), (-4, '−4')], xt=[(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    return f.svg('Waveforms of question 5.03')


@fig('5.05', 'qb2_5_05', 'Phasors of $v_1=10\\sin(\\omega t-40^\\circ)$ and $v_2=12\\sin(\\omega t-10^\\circ)$: $v_2$ leads $v_1$ by $30^\\circ$.')
def f505():
    return phasor_star([(10, -40, 'V_1 = 10∠−40°', 3), (12, -10, 'V_2 = 12∠−10°', 5)], title='v_2 leads v_1 by 30°').svg('Phasors')


@fig('5.06', 'qb2_5_06', 'Phasor diagram (cosine reference): $I_1=4\\angle145^\\circ$ and $I_2=5\\angle115^\\circ$; $i_1$ leads $i_2$ by $30^\\circ$.')
def f506():
    return phasor_star([(4, 145, 'I_1 = 4∠145°', 3), (5, 115, 'I_2 = 5∠115°', 5)], title='i_1 leads i_2 by 30°').svg('Phasors')


@fig('5.07', 'qb2_5_07', '$v=30\\sin400t$ V across $1\\ \\mu$F gives $i=12\\sin(400t+90^\\circ)$ mA: the current leads the voltage by $90^\\circ$.')
def f507():
    f = Fig(820, 340)
    ax = Axes(f, 70, 60, 640, 220, -90, 360, -34, 34)
    ax.frame(grid_x=[90, 270], xlabel='ωt', ylabel='v (V), i (mA)')
    ax.xticks([(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    ax.yticks([(30, '30'), (12, '12'), (-12, '−12'), (-30, '−30')])
    ax.curve(_sd(lambda r: 30 * math.sin(r)), 'sv'); ax.curve(_sd(lambda r: 12 * math.sin(r + math.pi / 2)), 'si')
    f.text(560, 66, 'v = 30 sin 400t', 'tv b', 'start'); f.text(560, 86, 'i = 12 sin(400t + 90°) mA', 'ti b', 'start')
    ax.dim(0, -26, 90, -26, '90°', dy=-8)
    return f.svg('Waveforms of question 5.07')


def _stairs(f, x, y, w, h, levels, T, unit, vmax, ylab, xtick_step=1, xlab='t (s)'):
    ax = Axes(f, x, y, w, h, 0, T * 1.08, -vmax * 1.25, vmax * 1.25)
    ax.frame(xlabel=xlab, ylabel=ylab)
    ax.xticks([(k, str(k)) for k in range(0, int(T) + 1, xtick_step) if k], 26)
    ax.yticks([(v, f'{v:g}') for v in sorted(set(l[0] for l in levels) | {0}) if v])
    t = 0
    pts = [(0, 0)]
    for v, d in levels:
        pts += [(t, v), (t + d, v)]
        t += d
    pts += [(t, 0)]
    f.add('<path d="M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts) + '" class="sv"/>')
    return ax


@fig('5.08', 'qb2_5_08', 'Staircase waveform, period 12 s: $3,2,1,-1,-3,-2$ V for 2 s each; $V_{rms}=\\sqrt{56/12}=2.160$ V.')
def f508():
    f = Fig(860, 360)
    ax = _stairs(f, 80, 50, 700, 250, [(3, 2), (2, 2), (1, 2), (-1, 2), (-3, 2), (-2, 2)], 12, 'V', 3, 'v (V)')
    ax.dim(0, 3.9, 12, 3.9, '1 cycle  (T = 12 s)', dy=-8)
    return f.svg('Waveform of question 5.08')


@fig('5.09', 'qb2_5_09', 'Current waveform, period 8 ms: ramp $0\\to20$ mA in 4 ms, $-5$ mA for 2 ms, then 0 for 2 ms.')
def f509():
    f = Fig(860, 330)
    ax = Axes(f, 80, 50, 700, 220, 0, 12, -9, 25)
    ax.frame(xlabel='t (ms)', ylabel='i (mA)')
    ax.xticks([(k, str(k)) for k in (2, 4, 6, 8, 10, 12)], 26); ax.yticks([(20, '20'), (-5, '−5')])
    pts = [(0, 0), (4, 20), (4, -5), (6, -5), (6, 0), (8, 0), (12, 20 * 4 / 4 * 0 + 20), (12, -5), (12, -5)]
    pts = [(0, 0), (4, 20), (4, -5), (6, -5), (6, 0), (8, 0), (12, 20), (12, -5), (12, -5)]
    f.add('<path d="M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts[:6]) + '" class="sv"/>')
    f.add('<path d="M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in [(8, 0), (10, 10)]) + '" class="sv dash"/>')
    ax.hline(20, 'sm dash', 0, 4); ax.hline(-5, 'sm dash', 0, 4)
    ax.fill(lambda t: 5 * t, 0, 4, 0, 'fillv') if False else None
    ax.dim(0, 24, 8, 24, 'T = 8 ms', dy=-8)
    return f.svg('Waveform of question 5.09')


@fig('5.10', 'qb2_5_10', 'Trapezoidal wave, period 8 (peak not legible so drawn as $V_m$): rise 0–1, flat 1–3, fall to $-V_m$ at 5, flat 5–7, rise 7–8.')
def f510():
    f = Fig(860, 330)
    ax = Axes(f, 80, 50, 700, 220, 0, 9.4, -1.4, 1.4)
    ax.frame(xlabel='t', ylabel='v')
    ax.xticks([(k, str(k)) for k in range(1, 9)], 26); ax.yticks([(1, 'V_m'), (-1, '−V_m')])
    pts = [(0, 0), (1, 1), (3, 1), (5, -1), (7, -1), (8, 0)]
    f.add('<path d="M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts) + '" class="sv"/>')
    ax.hline(1, 'sm dash', 0, 1); ax.hline(-1, 'sm dash', 0, 5)
    return f.svg('Waveform of question 5.10')


@fig('5.11', 'qb2_5_11', 'Two sources in series between the input terminals: $v_a=50\\sin(377t+30^\\circ)$ and $v_b=50\\sin(377t+60^\\circ)$.')
def f511():
    f = Fig(720, 320)
    xl, xr = 140, 560
    yt, yb = 70, 250
    f.terminal(xl, 130, '', 'left'); f.terminal(xl, 200, '', 'left')
    f.wire((xl, 130), (xl, yt)); f.wire((xl, 200), (xl, yb)); f.wire((xl, yt), (260, yt)); f.wire((380, yt), (xr, yt))
    f.rect(260, yt - 32, 120, 64, 'bx'); f.text(320, yt + 6, 'v_a', 'tv b')
    f.wire((xr, yt), (xr, 120)); f.wire((xr, 220), (xr, yb)); f.wire((xl, yb), (xr, yb))
    f.rect(xr - 34, 120, 68, 100, 'bx'); f.text(xr, 175, 'v_b', 'tv b')
    f.text(xl - 22, 125, '+', 'l b'); f.text(xl - 22, 210, '−', 'l b'); f.text(xl - 44, 172, 'e_{in}', 'tv b', 'end')
    f.text(268, yt + 52, '+', 'l b'); f.text(372, yt + 52, '−', 'l b')
    f.text(xr + 52, 128, '+', 'l b'); f.text(xr + 52, 220, '−', 'l b')
    return f.svg('Circuit of question 5.11')


@fig('5.11', 'qb2_5_11w', 'Waveforms: $v_a$, $v_b$ and their sum $e_{in}=96.59\\sin(377t+45^\\circ)$ V.')
def f511w():
    f = Fig(860, 340)
    wpanel(f, 70, 50, 700, 230, [(sinus(50, 30), 'si'), (sinus(50, 60), 'sg'), (sinus(96.59, 45), 'sv')], 96.59, -90, 360, 'volts', '', yt=[(96.59, '96.6'), (50, '50'), (-50, '−50'), (-96.59, '−96.6')], xt=[(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    f.text(300, 66, 'e_{in}', 'tv b'); f.text(120, 150, 'v_a', 'ti b'); f.text(120, 120, 'v_b', 'tg b')
    return f.svg('Waveforms of question 5.11')


@fig('5.11', 'qb2_5_11p', 'Phasor addition: $V_a=50\\angle30^\\circ$ and $V_b=50\\angle60^\\circ$ add to $E_{in}=96.59\\angle45^\\circ$ (peak).')
def f511p():
    return phasor_star([(50, 30, 'V_a = 50∠30°', 5), (50, 60, 'V_b = 50∠60°', 2), (96.59, 45, 'E_{in} = 96.59∠45°', 3)], title='Peak phasors', rmax=96.59).svg('Phasors')


@fig('5.13', 'qb2_5_13', 'Two boxed branches in parallel: $i_s=i_1+i_2$ with $i_s=20\\sin(\\omega t+60^\\circ)\\ \\mu$A and $i_2=6\\sin(\\omega t-30^\\circ)\\ \\mu$A.')
def f513():
    f = Fig(720, 340)
    xl, x1, x2 = 90, 300, 520
    yt, yb = 70, 280
    f.wire((xl, yt), (x2, yt)); f.wire((xl, yb), (x2, yb))
    f.cur(130, yt - 20, 210, yt - 20, 'i_s', lpos=(0, -10))
    for x, n in ((x1, 'i_1'), (x2, 'i_2')):
        f.wire((x, yt), (x, 120)); f.wire((x, 220), (x, yb)); f.rect(x - 40, 120, 80, 100, 'bx')
        f.cur(x - 22, 82, x - 22, 112, n, lpos=(-14, 4))
        f.dot(x, yt); f.dot(x, yb)
    f.text(x1, 175, '?', 'l b ty'); f.text(x2, 175, 'i_2', 'tv b')
    return f.svg('Circuit of question 5.13')


@fig('5.14', 'qb2_5_14', 'The two phasors of 5.14: $I=-3+j4=5\\angle126.87^\\circ$ and $V=j8e^{-j20^\\circ}=8\\angle70^\\circ$.')
def f514():
    return phasor_star([(5, 126.87, 'I = −3 + j4 = 5∠126.87°', 5), (8, 70, 'V = 8∠70°', 3)], title='Rectangular and polar forms').svg('Phasors')


@fig('5.15', 'qb2_5_15', 'The phasors of 5.15: $6\\angle-40^\\circ$ A and $4\\angle40^\\circ$ V.')
def f515():
    return phasor_star([(6, -40, 'I = 6∠−40° A', 5), (4, 40, 'V = 4∠40° V', 3)], title='Phasors of the two sinusoids', rmax=6).svg('Phasors')


@fig('5.T3', 'qb2_5_t3', 'Phase relations: in a resistor $V$ and $I$ are in phase; in an inductor $V$ leads $I$ by $90^\\circ$; in a capacitor $I$ leads $V$ by $90^\\circ$.')
def f5t3():
    f = Fig(980, 300)
    for k, (title, vang, iang) in enumerate((('Resistor: V = RI', 0, 0), ('Inductor: V = jωL I', 90, 0), ('Capacitor: I = jωC V', 0, 90))):
        ox, oy = 170 + 320 * k, 170
        f.text(ox, 40, title, 'l b ty')
        f.arrow(ox - 110, oy, ox + 130, oy, 'ax', 'fm', 8); f.arrow(ox, oy + 90, ox, oy - 100, 'ax', 'fm', 8)
        for ang, cls, fc, tc, lab in ((vang, 'sv', 'fv', 'tv', 'V'), (iang, 'si', 'fi', 'ti', 'I')):
            L = 100 if ang == 0 and cls == 'sv' else 80
            x2, y2 = ox + L * math.cos(math.radians(ang)), oy - L * math.sin(math.radians(ang))
            f.arrow(ox, oy, x2, y2, cls, fc, 10)
            f.text(x2 + (12 if ang == 0 else 14), y2 + (-6 if ang else (-10 if cls == 'sv' else 22)), lab, tc + ' b', 'start')
    return f.svg('Phasor relations')


@fig('5.T4', 'qb2_5_t4', '$v=V_m\\sin\\omega t$ and $i=I_m\\sin(\\omega t-60^\\circ)$: $i$ lags $v$ by $60^\\circ$ (it reaches each peak $60^\\circ$ later).')
def f5t4():
    f = Fig(860, 320)
    ax = wpanel(f, 70, 50, 700, 210, [(sinus(1, 0), 'sv'), (sinus(1, -60), 'si')], 1, 0, 400, '', '', yt=[(1, '1'), (-1, '−1')], xt=[(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')])
    f.text(150, 66, 'v (reference)', 'tv b', 'end'); f.text(330, 66, 'i (lagging)', 'ti b', 'start')
    ax.dim(90, -1.12, 150, -1.12, '60°', dy=-8)
    return f.svg('Leading and lagging')


@fig('5.T5', 'qb2_5_t5', 'Impedance magnitude against frequency: $R$ is flat, $X_L=\\omega L$ rises, $X_C=1/\\omega C$ falls. At dc an inductor is a short and a capacitor an open circuit; at very high frequency the reverse.')
def f5t5():
    f = Fig(780, 360)
    ax = Axes(f, 80, 50, 620, 250, 0, 4, 0, 4)
    ax.frame(xlabel='ω', ylabel='|Z|')
    ax.curve(lambda w: 1.5, 'sg'); ax.curve(lambda w: w, 'sv'); ax.curve(lambda w: 1.0 / max(w, 0.25), 'si', x0=0.25)
    f.text(690, ax.Y(1.5) - 8, 'R', 'tg b'); f.text(660, ax.Y(3.5), 'X_L = ωL', 'tv b', 'end'); f.text(150, ax.Y(3.6), 'X_C = 1/ωC', 'ti b', 'start')
    f.text(120, 330, 'dc: L = short, C = open', 's m', 'start'); f.text(440, 330, 'high ω: L = open, C = short', 's m', 'start')
    return f.svg('Impedance against frequency')


@fig('5.T2', 'qb2_5_t2', 'An elementary ac generator: a loop turning in a magnetic field cuts flux, producing $e=E_m\\sin\\theta$ that is brought out through slip rings.')
def f5t2():
    f = Fig(940, 400)
    # poles
    f.rect(70, 90, 70, 180, 'bx'); f.text(105, 188, 'N', 'l b ty'); f.rect(390, 90, 70, 180, 'bx'); f.text(425, 188, 'S', 'l b ty')
    for y in (120, 160, 200, 240):
        f.arrow(150, y, 380, y, 'sm', 'fm', 7)
    f.text(265, 82, 'magnetic field B', 's m')
    cx, cy, r = 265, 180, 62
    th = math.radians(40)
    px, py = r * math.cos(th), r * math.sin(th)
    f.line(cx - px, cy + py, cx + px, cy - py, 'sv'); f.circle(cx - px, cy + py, 6, 'w fs'); f.circle(cx + px, cy - py, 6, 'w fs')
    f.arrow(cx, cy, cx + 90, cy, 'ax', 'fm', 7); f.path(f'M{cx + 40} {cy} A40 40 0 0 0 {cx + 40 * math.cos(th):.1f} {cy - 40 * math.sin(th):.1f}', 'sm')
    f.text(cx + 52, cy - 12, 'θ = ωt', 's b ty', 'start')
    f.text(265, 305, 'loop (seen end-on) rotating at ω', 's m')
    f.text(265, 335, 'slip rings and brushes → load', 's m')
    ax = Axes(f, 560, 90, 330, 200, 0, 360, -1.3, 1.3)
    ax.frame(xlabel='θ', ylabel='e'); ax.xticks([(90, '90°'), (180, '180°'), (270, '270°'), (360, '360°')]); ax.yticks([(1, 'E_m'), (-1, '−E_m')])
    ax.curve(_sd(math.sin), 'sv'); ax.dot(40, math.sin(math.radians(40)), 'fy')
    f.text(725, 70, 'emf of the loop', 'l b ty')
    return f.svg('Alternating-current generator')


# ====================================================================== category 6: dc circuits and transients
def swh(f, x1, x2, y, label='', arrow=None, closed=False):
    """horizontal switch between (x1,y) and (x2,y); the label says what happens at t = 0."""
    f.wire((x1 - 30, y), (x1, y)); f.wire((x2, y), (x2 + 30, y))
    f.circle(x1, y, 3.5, 'w fs'); f.circle(x2, y, 3.5, 'w fs')
    if closed:
        f.line(x1, y, x2, y, 'w')
    else:
        f.line(x1, y, x2 - 6, y - 24, 'w')
    if label:
        f.text((x1 + x2) / 2, y - 40, label + ({'close': '  (closes)', 'open': '  (opens)'}.get(arrow, '')), 's ty b')


def sw_single(f, x, y_top, y_bot, label=''):
    pass


@fig('6.01', 'qb2_6_01', 'The two resistor chains of 6.01. In (i) $R_3$ hangs from the middle node and its other end goes nowhere, so no current flows in it.')
def f601():
    f = Fig(960, 380)
    f.text(480, 28, '(i)', 'l b ty')
    y = 100
    f.terminal(60, y, 'a', 'top')
    f.comp('R', 60, y, 200, y, 'R_1', '1.2 kΩ'); f.comp('R', 200, y, 340, y, 'R_2', '2.7 kΩ')
    f.dot(340, y); f.comp('R', 340, y, 480, y, 'R_4', '8.2 kΩ'); f.terminal(480, y, 'b', 'top')
    f.comp('R', 340, y, 340, y + 90, 'R_3', '3.3 kΩ', pos='right'); f.circle(340, y + 90, 4, 'w fs')
    f.text(340, y + 126, 'open end', 's m')
    f.text(480, 220, '(ii)', 'l b ty')
    y2 = 290
    f.terminal(40, y2, 'a', 'top')
    xs = [40, 220, 400, 580, 760, 920]
    labs = [('R_1', '8.2 kΩ'), ('R_2', '10 kΩ'), ('R_3', '9.1 kΩ'), ('R_4', '1.8 kΩ'), ('R_5', '2.7 kΩ')]
    for i, (l, v) in enumerate(labs):
        f.comp('R', xs[i], y2, xs[i + 1], y2, l, v)
    f.terminal(920, y2, 'b', 'top')
    return f.svg('Circuit of question 6.01')


@fig('6.02', 'qb2_6_02', 'The circuit of 6.02: the 30 mA source, the 5 kΩ and the 20 kΩ share one top wire; the 1 kΩ + 3 kΩ pair is the second path to the bottom wire.')
def f602():
    f = Fig(780, 340)
    yt, yb = 70, 260
    xs = [110, 270, 430, 600]
    f.wire((xs[0], yt), (xs[3], yt)); f.wire((xs[0], yb), (xs[3], yb))
    f.comp('I', xs[0], yb, xs[0], yt, 'I', '30 mA', pos='left')
    f.dot(xs[1], yt); f.dot(xs[1], yb); f.comp('R', xs[1], yt, xs[1], yb, '5 kΩ', '', pos='right')
    f.dot(xs[2], yt); f.dot(xs[2], yb); f.comp('R', xs[2], yt, xs[2], yb, '20 kΩ', '', pos='right')
    f.text(xs[2] - 40, yt + 24, '+', 'l b'); f.text(xs[2] - 40, yb - 12, '−', 'l b'); f.text(xs[2] - 52, (yt + yb) / 2 + 5, 'v₂', 'tv b', 'end')
    f.dot(xs[3], yt); f.dot(xs[3], yb)
    stack(f, xs[3], yt, yb, [('R', '1 kΩ', ''), ('R', '3 kΩ', '')], pos='right')
    ym = (yt + yb) / 2
    f.text(xs[3] - 22, ym + 36, '+', 'l b', 'end'); f.text(xs[3] - 22, yb - 10, '−', 'l b', 'end'); f.text(xs[3] - 44, ym + 74, 'v₁', 'tv b', 'end')
    return f.svg('Circuit of question 6.02')


@fig('6.04', 'qb2_6_04', 'The circuit of 6.04 with its three nodes marked: the nodes are the reference, the node after the 1 Ω and the node after the 4 Ω.')
def f604():
    f = Fig(760, 320)
    yt, yb = 80, 250
    f.comp('V', 100, yb, 100, yt, '12 V', '', pos='left')
    f.wire((100, yt), (160, yt)); f.comp('R', 160, yt, 300, yt, '1 Ω', ''); f.dot(300, yt)
    f.comp('R', 300, yt, 300, yb, '8 Ω', '', pos='right'); f.dot(300, yb)
    f.comp('R', 300, yt, 460, yt, '4 Ω', ''); f.dot(460, yt)
    f.comp('R', 460, yt, 460, yb, '5 Ω', '', pos='right'); f.dot(460, yb)
    f.wire((460, yt), (610, yt)); f.comp('I', 610, yt, 610, yb, '2 A', '', pos='right'); f.wire((100, yb), (610, yb))
    f.text(300, yt - 34, '①', 'l b ty'); f.text(460, yt - 34, '②', 'l b ty'); f.text(380, yb + 34, '0 (reference)', 's m')
    return f.svg('Circuit of question 6.04')


@fig('6.05', 'qb2_6_05', 'The network of 6.05: the 24 V source feeds the left column (20 Ω over 10 Ω) and the right column (60 Ω over 50 Ω, then 20 Ω back to the bottom wire); 40 Ω joins the two middle nodes.')
def f605():
    f = Fig(780, 340)
    yt, yb, ym = 70, 270, 170
    xl, xr = 260, 560
    f.comp('V', 100, yb, 100, yt, '24 V', '', pos='left')
    f.wire((100, yt), (xr, yt)); f.wire((100, yb), (xr - 150, yb))
    f.dot(xl, yt); f.dot(xl, yb); f.dot(xr, yt)
    f.comp('R', xl, yt, xl, ym, '20 Ω', '', pos='left'); f.comp('R', xl, ym, xl, yb, '10 Ω', '', pos='left')
    f.comp('R', xr, yt, xr, ym, '60 Ω', '', pos='right'); f.comp('R', xr, ym, xr, yb, '50 Ω', '', pos='right')
    f.dot(xl, ym); f.dot(xr, ym)
    f.comp('R', xl, ym, xr, ym, '40 Ω', '', pos='top')
    f.comp('R', xr, yb, xr - 150, yb, '20 Ω', '', pos='bottom'); f.dot(xr - 150, yb)
    f.cur(130, yt, 210, yt, 'I_o', lpos=(0, -12))
    return f.svg('Circuit of question 6.05')


@fig('6.06', 'qb2_6_06', 'The circuit of 6.06: under dc both capacitors are open circuits, so only the 60 V, 20 Ω, 10 Ω, 40 Ω loop carries current.')
def f606():
    f = Fig(860, 340)
    yt, yb = 70, 270
    xp, xq, xr = 150, 440, 700
    f.wire((xp, yt), (xr, yt)); f.wire((xp, yb), (xr, yb))
    # top wire carries 10 ohm between P and Q, 50 ohm between Q and R: draw them as parts on the wire
    f.comp('R', xp + 40, yt, xq - 40, yt, '10 Ω', '', pos='top') if False else None
    return _f606(f, yt, yb, xp, xq, xr)


def _f606(f, yt, yb, xp, xq, xr):
    f = Fig(860, 340)
    f.wire((xp - 60, yt), (xp, yt)); f.wire((xr, yt), (xr + 0, yt))
    f.comp('R', xp, yt, xq, yt, '10 Ω', '', pos='top'); f.comp('R', xq, yt, xr, yt, '50 Ω', '', pos='top')
    f.wire((xp - 60, yb), (xr, yb)); f.wire((xp - 60, yt), (xp - 60, yt))
    # left column: 40 ohm || C1 between P and bottom
    f.dot(xp, yt); f.dot(xp, yb)
    f.wire((xp, yt), (xp - 60, yt)); f.wire((xp - 60, yt), (xp - 60, 120))
    f.comp('R', xp - 60, 120, xp - 60, 220, '40 Ω', '', pos='left'); f.wire((xp - 60, 220), (xp - 60, yb)); f.dot(xp - 60, yb)
    f.comp('C', xp, yt, xp, yb, 'C_1', '', pos='right')
    f.text(xp + 56, 108, '+', 'l b'); f.text(xp + 56, 245, '−', 'l b'); f.text(xp + 96, 175, 'v₁', 'tv b')
    # middle: 20 ohm and 60 V
    f.dot(xq, yt); f.dot(xq, yb)
    f.comp('R', xq, yt, xq, 165, '20 Ω', '', pos='right'); f.comp('V', xq, yb, xq, 165, '60 V', '', pos='right')
    # right: C2
    f.dot(xr, yt); f.dot(xr, yb)
    f.comp('C', xr, yt, xr, yb, 'C_2', '', pos='right')
    f.text(xr - 20, 108, '+', 'l b', 'end'); f.text(xr - 20, 245, '−', 'l b', 'end'); f.text(xr - 56, 175, 'v₂', 'tv b', 'end')
    return f.svg('Circuit of question 6.06')


@fig('6.07', 'qb2_6_07', 'The circuit of 6.07. Under dc the inductor is a short and the capacitor an open circuit.')
def f607():
    f = Fig(780, 320)
    yt, yb = 80, 250
    f.comp('I', 100, yb, 100, yt, '10 A', '', pos='left')
    f.wire((100, yt), (230, yt)); f.wire((100, yb), (540, yb))
    f.dot(230, yt); f.dot(230, yb); f.comp('R', 230, yt, 230, yb, '6 Ω', '', pos='right')
    f.comp('L', 230, yt, 400, yt, 'L', '6 H', pos='top'); f.cur(270, yt + 26, 360, yt + 26, 'i_L', lpos=(0, 20), cls='ti')
    f.dot(400, yt); f.dot(400, yb); f.comp('R', 400, yt, 400, yb, '2 Ω', '', pos='left')
    f.wire((400, yt), (540, yt)); f.dot(540, yt); f.dot(540, yb)
    f.comp('C', 540, yt, 540, yb, 'C', '4 F', pos='left')
    f.text(584, 126, '+', 'l b', 'start'); f.text(584, 238, '−', 'l b', 'start'); f.text(584, 182, 'v_C', 'tv b', 'start')
    return f.svg('Circuit of question 6.07')


@fig('6.08', 'qb2_6_08', 'The circuit of 6.08: a 24 V source with a 4 Ω series and a 4 Ω shunt resistor, a switch that closes at $t=0$, and the 4 H coil with its 8 Ω resistor carrying $i_o$.')
def f608():
    f = Fig(860, 330)
    yt, yb = 90, 250
    f.comp('V', 90, yb, 90, yt, '24 V', '', pos='left'); f.wire((90, yb), (700, yb))
    f.comp('R', 90, yt, 250, yt, '4 Ω', '', pos='top'); f.dot(250, yt); f.dot(250, yb); f.comp('R', 250, yt, 250, yb, '4 Ω', '', pos='right')
    swh(f, 330, 410, yt, 't = 0', arrow='close')
    f.wire((250, yt), (300, yt))
    f.comp('L', 440, yt, 600, yt, '4 H', '', pos='top'); f.cur(470, yt, 560, yt, 'i_o', lpos=(0, 26), cls='ti')
    f.wire((600, yt), (700, yt)); f.dot(700, yt); f.dot(700, yb); f.comp('R', 700, yt, 700, yb, '8 Ω', '', pos='right')
    return f.svg('Circuit of question 6.08')


@fig('6.09', 'qb2_6_09', 'The circuit of 6.09: a 6 V source, a 2 kΩ resistor and a switch that opens at $t=0$ leave the 4 kΩ resistor and the 3 mF capacitor to discharge together.')
def f609():
    f = Fig(780, 320)
    yt, yb = 90, 240
    f.comp('V', 90, yb, 90, yt, '6 V', '', pos='left'); f.wire((90, yb), (560, yb))
    f.comp('R', 90, yt, 240, yt, '2 kΩ', '', pos='top')
    swh(f, 300, 380, yt, 't = 0', arrow='open')
    f.wire((240, yt), (270, yt)); f.wire((410, yt), (540, yt))
    f.comp('R', 460, yt, 460, yb, '4 kΩ', '', pos='right'); f.dot(460, yt); f.dot(460, yb)
    f.wire((410, yt), (460, yt)); f.dot(560, yt); f.dot(560, yb); f.wire((460, yt), (560, yt)); f.comp('C', 560, yt, 560, yb, '3 mF', '', pos='right')
    f.text(432, 128, '+', 'l b', 'end'); f.text(432, 228, '−', 'l b', 'end'); f.text(412, 182, 'v_o', 'tv b', 'end')
    return f.svg('Circuit of question 6.09')


@fig('6.10', 'qb2_6_10', 'The circuit of 6.10: the make-before-break switch moves from A to B at $t=0$. Before, the source drives the 4 H coil through 30 Ω; after, the coil and 10 Ω discharge into the 0.25 F capacitor.')
def f610():
    f = Fig(860, 360)
    yt, yb = 80, 290
    f.comp('V', 90, yb, 90, yt, '20 V', '', pos='left'); f.wire((90, yb), (600, yb))
    f.comp('R', 90, yt, 250, yt, '30 Ω', '', pos='top')
    f.wire((250, yt), (290, yt)); f.circle(290, yt, 3.5, 'w fs'); f.text(290, yt - 14, 'A', 's ty b')
    f.circle(520, yt, 3.5, 'w fs'); f.text(520, yt - 14, 'B', 's ty b')
    f.wire((520, yt), (600, yt)); f.dot(600, yt); f.dot(600, yb); f.comp('C', 600, yt, 600, yb, '0.25 F', '', pos='right')
    f.text(574, 120, '+', 'l b', 'end'); f.text(574, 270, '−', 'l b', 'end'); f.text(560, 195, 'v', 'tv b', 'end')
    # pole and branch
    f.circle(405, 140, 3.5, 'w fs'); f.line(405, 140, 292, yt + 6, 'w'); f.path(f'M{405} {140} L{520} {yt + 6}', 'sy dash')
    f.add('<path d="M470 100 q22 -6 36 6" class="sy" fill="none"/><path d="M509 108 l-9 0 l4 -8 z" class="fy"/>')
    f.wire((405, 140), (405, 150)); f.comp('L', 405, 150, 405, 225, '4 H', '', pos='left'); f.comp('R', 405, 225, 405, yb, '10 Ω', '', pos='right') if False else None
    f.wire((405, 225), (405, 232)); f.comp('R', 405, 232, 405, yb, '10 Ω', '', pos='right'); f.dot(405, yb)
    f.text(430, 185, 't = 0: A → B', 's ty b', 'start')
    return f.svg('Circuit of question 6.10')


@fig('6.11', 'qb2_6_11', 'The circuit of 6.11: a 40 V source charges a 1000 μF capacitor (initially 25 V) through 200 Ω after the switch closes.')
def f611():
    f = Fig(760, 320)
    yt, yb = 90, 240
    f.comp('V', 90, yb, 90, yt, '40 V', '', pos='left'); f.wire((90, yb), (540, yb))
    swh(f, 190, 270, yt, 't = 0', arrow='close'); f.wire((90, yt), (160, yt))
    f.comp('R', 330, yt, 470, yt, '200 Ω', '', pos='top'); f.wire((300, yt), (330, yt)); f.wire((470, yt), (540, yt))
    f.dot(540, yt); f.dot(540, yb); f.comp('C', 540, yt, 540, yb, '1000 μF', '', pos='left')
    f.text(570, 120, '+', 'l b', 'start'); f.text(570, 228, '−', 'l b', 'start'); f.text(572, 175, 'v_C', 'tv b', 'start')
    f.cur(500, 118, 500, 150, 'i_C', lpos=(-22, 0), cls='ti') if False else None
    f.cur(660, 118, 660, 178, 'i_C', lpos=(26, 0), cls='ti')
    return f.svg('Circuit of question 6.11')


@fig('6.12', 'qb2_6_12', 'The circuit of 6.12: with the switch in position a, the capacitor is charged by the 12 V source through the 1 Ω and 2 Ω divider; at $t=0$ it moves to b, where the capacitor, 2.5 H, 10 Ω and the 10 V source form a series RLC loop.')
def f612():
    f = Fig(1000, 380)
    yt, yb = 90, 300
    f.comp('V', 80, yb, 80, yt, '12 V', '', pos='left'); f.wire((80, yb), (900, yb))
    f.comp('R', 80, yt, 220, yt, '1 Ω', '', pos='top'); f.dot(220, yt); f.dot(220, yb); f.comp('R', 220, yt, 220, yb, '2 Ω', '', pos='right')
    f.wire((220, yt), (330, yt)); f.circle(330, yt, 3.5, 'w fs'); f.text(330, yt - 14, 'a', 's ty b')
    f.circle(540, yt, 3.5, 'w fs'); f.text(540, yt - 14, 'b', 's ty b')
    f.circle(435, 160, 3.5, 'w fs'); f.line(435, 160, 332, yt + 6, 'w'); f.path(f'M435 160 L538 {yt + 6}', 'sy dash')
    f.add('<path d="M468 112 q22 -6 36 6" class="sy" fill="none"/><path d="M507 120 l-9 0 l4 -8 z" class="fy"/>')
    f.text(520, 160, 't = 0: a → b', 's ty b', 'start')
    f.wire((435, 160), (435, 190)); f.comp('C', 435, 190, 435, yb, 'C', '1/40 F', pos='left'); f.dot(435, yb)
    f.text(468, 225, '+', 'l b'); f.text(468, 285, '−', 'l b'); f.text(500, 255, 'v', 'tv b', 'start') if False else None
    f.text(454, 262, 'v', 'tv b', 'start')
    f.wire((540, yt), (580, yt)); f.comp('L', 580, yt, 720, yt, '2.5 H', '', pos='top')
    f.comp('R', 720, yt, 840, yt, '10 Ω', '', pos='top'); f.text(742, yt + 24, '−', 'l b', 'end') if False else None
    f.text(730, yt + 26, '−', 'l b'); f.text(830, yt + 26, '+', 'l b'); f.text(780, yt + 48, 'v_R', 'tv b')
    f.wire((840, yt), (900, yt)); f.comp('V', 900, yb, 900, yt, '10 V', '', pos='right')
    return f.svg('Circuit of question 6.12')


@fig('6.13', 'qb2_6_13', 'The series RLC circuit of 6.13: a 50 V source is applied at $t=0$ to $R=3$ kΩ, $L=10$ H and $C=200$ μF.')
def f613():
    c = sw_loop(('V', 'V', '50 V', 1), [('SW', 't = 0', ''), ('R', 'R', '3 kΩ'), ('L', 'L', '10 H'), ('C', 'C', '200 μF')], h=240)
    c.f.cur(280, 70, 330, 70, 'i', lpos=(0, -12), cls='ti') if False else None
    return c.svg('Series RLC circuit of question 6.13')


@fig('6.T1', 'qb2_6_t1', 'Natural response of a series RLC circuit in the three damping cases (same initial conditions; $\\alpha=R/2L$, $\\omega_0=1/\\sqrt{LC}$).')
def f6t1():
    f = Fig(1000, 330)
    specs = [('Overdamped', 'α > ω₀   (R > 2√(L/C))', lambda t: (math.exp(-0.6 * t) - math.exp(-3.4 * t)) / 0.5, 'real roots, no oscillation'),
             ('Critically damped', 'α = ω₀   (R = 2√(L/C))', lambda t: 2.718281828 * t * math.exp(-t), 'fastest decay without overshoot'),
             ('Underdamped', 'α < ω₀   (R < 2√(L/C))', lambda t: 1.35 * math.exp(-0.45 * t) * math.sin(2.2 * t), 'complex roots: decaying oscillation')]
    for k, (nm, cond, fn, sub) in enumerate(specs):
        ax = Axes(f, 50 + k * 320, 70, 260, 170, 0, 9, -0.6, 1.4)
        ax.frame(xlabel='t', ylabel='i')
        ax.curve(fn, 'sv', 300)
        f.text(ax.x + 130, 28, nm, 'l b ty'); f.text(ax.x + 130, 48, cond, 's')
        f.text(ax.x + 130, 280, sub, 's m')
    return f.svg('Damping responses of a series RLC circuit')


@fig('6.T2', 'qb2_6_t2', 'KCL at a node (currents in = currents out) and KVL around a loop (voltage rises = voltage drops).')
def f6t2():
    f = Fig(1000, 340)
    # KCL
    f.text(240, 36, 'KCL: the algebraic sum of currents at a node is 0', 'l b ty')
    cx, cy = 240, 190
    f.dot(cx, cy, 6)
    for ang, lab, inward in [(150, 'i₁', True), (210, 'i₂', True), (30, 'i₃', False), (330, 'i₄', False)]:
        a = math.radians(ang); x2, y2 = cx + 140 * math.cos(a), cy - 140 * math.sin(a)
        f.wire((cx, cy), (x2, y2))
        mx, my = cx + 90 * math.cos(a), cy - 90 * math.sin(a)
        a1 = (x2, y2, mx, my) if inward else (mx - 20 * math.cos(a), my + 20 * math.sin(a), mx + 20 * math.cos(a), my - 20 * math.sin(a))
        if inward:
            f.cur(x2 + 0, y2, cx + 70 * math.cos(a), cy - 70 * math.sin(a), lab, lpos=(0, -12 if ang < 180 else 18), cls='ti') if False else f.cur(cx + 130 * math.cos(a), cy - 130 * math.sin(a), cx + 55 * math.cos(a), cy - 55 * math.sin(a), lab, lpos=(-8, -12 if ang < 180 else 20), cls='ti')
        else:
            f.cur(cx + 55 * math.cos(a), cy - 55 * math.sin(a), cx + 130 * math.cos(a), cy - 130 * math.sin(a), lab, lpos=(8, -12 if ang < 180 else 20), cls='tv')
    f.text(240, 330, 'i₁ + i₂ = i₃ + i₄', 'l b')
    # KVL
    f.text(740, 36, 'KVL: the algebraic sum of voltages around a loop is 0', 'l b ty')
    x1, x2, yt, yb = 600, 880, 90, 270
    f.comp('V', x1, yb, x1, yt, 'E', '', pos='left')
    f.wire((x1, yt), (640, yt)); f.comp('R', 640, yt, 760, yt, 'R_1', '', pos='top'); f.wire((760, yt), (x2, yt))
    f.comp('R', x2, yt, x2, yb, 'R_2', '', pos='right'); f.wire((x2, yb), (x1, yb))
    f.arc_arrow(740, 180, 38, 150, -150, 'sg', 'fg') if False else None
    f.text(740, 185, 'loop', 's tg'); f.text(740, 202, 'direction ↻', 's tg'); f.text(700, yt + 28, 'v₁', 'tv b'); f.text(x2 - 30, 190, 'v₂', 'tv b', 'end')
    f.text(740, 330, 'E − v₁ − v₂ = 0', 'l b')
    return f.svg('KCL and KVL')


# ====================================================================== category 7: network theorems
def lbl_ab(f, x, yt, yb, side='right'):
    f.terminal(x, yt, 'a', 'top'); f.terminal(x, yb, 'b', 'bottom')


@fig('7.01', 'qb2_7_01', 'The network of 7.01 (phasors in rms volts and amps): find the Thévenin equivalent seen from the terminals $a$–$b$.')
def f701():
    c = Ckt(800, 320, x0=110, yt=90, yb=250)
    f = c.f
    c.src('AC', 'E_1', '120∠0° V', pos='left'); f.text(96, 150, '+', 'l b', 'end')
    c.ser('R', 'R', '10 Ω', span=150)
    c.shunt('Z', 'jX_L', '8 Ω', pos='right', adv=0) if False else None
    c.shunt('L', 'jX_L', '8 Ω', pos='right', adv=40)
    c.ser('C', 'X_C', '−j8 Ω', span=150)
    c.shunt('I', 'I', '0.5∠60° A', pos='right', adv=100)
    c.terms()
    return c.svg('Network of question 7.01')


@fig('7.02', 'qb2_7_02', 'The network of 7.02. The 68 Ω resistor between $a$ and $b$ is the element taken away; the Norton equivalent is found from the rest.')
def f702():
    f = Fig(900, 360)
    yt, yb = 80, 280
    f.comp('AC', 90, yb, 90, yt, 'E_1', '120∠30° V', pos='left'); f.wire((90, yb), (560, yb)); f.text(76, 160, '+', 'l b', 'end')
    f.comp('R', 90, yt, 230, yt, 'R_1', '3 Ω'); f.dot(230, yt); f.dot(230, yb)
    stack(f, 230, yt, yb, [('R', 'R_2', '8 Ω'), ('C', 'X_C', '−j8 Ω')], pos='right')
    f.comp('L', 230, yt, 370, yt, 'X_L', 'j4 Ω'); f.dot(370, yt); f.dot(370, yb)
    f.comp('R', 370, yt, 370, yb, 'R_3', '68 Ω', pos='left')
    f.terminal(420, yt, 'a', 'top'); f.terminal(420, yb, 'b', 'bottom'); f.wire((370, yt), (416, yt)); f.wire((370, yb), (416, yb)) if False else None
    f.wire((370, yt), (560, yt)); f.dot(560, yt); f.dot(560, yb)
    stack(f, 560, yt, yb, [('R', 'R_4', '40 Ω'), ('AC', 'E_2', '108 V')], pos='right')
    f.text(546, 208, '+', 'l b', 'end')
    return f.svg('Network of question 7.02')


@fig('7.03', 'qb2_7_03', 'The network of 7.03: a 10 V source, a coil $jX_L=j8$ Ω in series and a capacitor $-j2$ Ω across the line; $R$ is the element the equivalent is found for.')
def f703():
    c = Ckt(780, 320, x0=110, yt=90, yb=250)
    f = c.f
    c.src('AC', 'E', '10∠0° V', pos='left'); f.text(96, 150, '+', 'l b', 'end')
    c.ser('L', 'X_L', 'j8 Ω', span=160)
    c.shunt('C', 'X_C', '−j2 Ω', pos='right', adv=140)
    f.terminal(c.x, 90, 'a', 'top'); f.terminal(c.x, 250, 'b', 'bottom')
    f.wire((c.x, 90), (c.x + 80, 90)); f.wire((c.x, 250), (c.x + 80, 250))
    f.dot(c.x + 80, 90); f.dot(c.x + 80, 250)
    f.comp('R', c.x + 80, 90, c.x + 80, 250, 'R', '', pos='right')
    return f.svg('Network of question 7.03')


@fig('7.04', 'qb2_7_04a', 'Fig. 1 of 7.04: the dc network whose Thévenin equivalent at the output terminals is wanted.')
def f704a():
    f = Fig(780, 330)
    yt, yb = 90, 250
    f.comp('V', 90, yb, 90, yt, '12 V', '', pos='left'); f.wire((90, yt), (190, yt)); f.wire((90, yb), (190, yb))
    f.dot(190, yt); f.dot(190, yb); f.comp('R', 190, yt, 190, yb, '1 Ω', '', pos='left') if False else None
    f.comp('R', 190, yb, 190, yt, '1 Ω', '', pos='left')
    f.comp('R', 190, yt, 340, yt, '3 Ω', '', pos='top'); f.comp('R', 190, yb, 340, yb, '2 Ω', '', pos='bottom')
    f.dot(340, yt); f.dot(340, yb); f.comp('R', 340, yt, 340, yb, '7 Ω', '', pos='right')
    f.comp('R', 340, yt, 500, yt, '3 Ω', '', pos='top'); f.comp('R', 340, yb, 500, yb, '3 Ω', '', pos='bottom')
    f.terminal(500, yt, 'a', 'top'); f.terminal(500, yb, 'b', 'bottom')
    return f.svg('Fig. 1 of question 7.04')


@fig('7.04', 'qb2_7_04b', 'Fig. 2 of 7.04: find the current through the 5 Ω load.')
def f704b():
    f = Fig(780, 330)
    yt, yb = 90, 250
    f.comp('V', 90, yb, 90, yt, '120 V', '', pos='left'); f.wire((90, yb), (520, yb))
    f.comp('R', 90, yt, 220, yt, '4 Ω', '', pos='top'); f.dot(220, yt); f.dot(220, yb); f.comp('R', 220, yt, 220, yb, '4 Ω', '', pos='right')
    f.comp('R', 220, yt, 370, yt, '8 Ω', '', pos='top'); f.dot(370, yt); f.dot(370, yb); f.comp('R', 370, yt, 370, yb, '10 Ω', '', pos='right')
    f.wire((370, yt), (520, yt)); f.dot(520, yt); f.dot(520, yb)
    f.comp('R', 520, yt, 520, yb, 'R_L', '5 Ω', pos='right')
    f.cur(400, yt, 470, yt, 'I_L', lpos=(0, -12), cls='ti') if False else None
    return f.svg('Fig. 2 of question 7.04')


@fig('7.05', 'qb2_7_05', 'The network of 7.05: find the Norton equivalent as seen by the resistor $R$ (the middle branch).')
def f705():
    f = Fig(800, 340)
    yt, yb = 80, 270
    f.wire((130, yt), (610, yt)); f.wire((130, yb), (610, yb))
    f.dot(130, yt); f.dot(130, yb)
    stack(f, 130, yt, yb, [('R', 'R_1', '3 Ω'), ('V', 'E_1', '18 V', 1)], pos='right')
    f.dot(370, yt); f.dot(370, yb); f.comp('R', 370, yt, 370, yb, 'R', '', pos='right')
    f.dot(610, yt); f.dot(610, yb)
    stack(f, 610, yt, yb, [('R', 'R_2', '8 Ω'), ('V', 'E_2', '12 V', -1)], pos='left')
    return f.svg('Network of question 7.05')


@fig('7.06', 'qb2_7_06', 'The network of 7.06: the capacitor $X_C=32$ Ω between $a$ and $b$ is removed; find the Thévenin equivalent of the rest.')
def f706():
    c = Ckt(780, 320, x0=120, yt=90, yb=250)
    f = c.f
    c.src('I', 'I', '0.1∠0° A', pos='left')
    c.gap(70)
    x = c.x
    stack(f, x, 90, 250, [('R', 'R_1', '20 Ω'), ('L', 'X_L', 'j20 Ω')], pos='right')
    f.dot(x, 90); f.dot(x, 250)
    f.wire((x, 90), (x + 200, 90)); f.wire((x, 250), (x + 200, 250))
    f.dot(x + 200, 90); f.dot(x + 200, 250); f.comp('R', x + 200, 90, x + 200, 250, 'R_2', '68 Ω', pos='right')
    f.wire((x + 200, 90), (x + 320, 90)); f.wire((x + 200, 250), (x + 320, 250))
    f.terminal(x + 320, 90, 'a', 'top'); f.terminal(x + 320, 250, 'b', 'bottom')
    return f.svg('Network of question 7.06')


@fig('7.07', 'qb2_7_07', 'The network of 7.07 (rms phasors): two source branches in parallel, then $X_C=8$ Ω in series with the load $Z_L$.')
def f707():
    f = Fig(900, 350)
    yt, yb = 80, 280
    f.wire((140, yt), (620, yt)); f.wire((140, yb), (620, yb))
    f.dot(140, yt); f.dot(140, yb)
    stack(f, 140, yt, yb, [('R', 'R_1', '3 Ω'), ('L', 'X_{L1}', 'j4 Ω'), ('AC', 'E_1', '100∠0° V')], pos='right')
    f.text(126, 226, '+', 'l b', 'end'); f.text(366, 226, '+', 'l b', 'end')
    f.dot(380, yt); f.dot(380, yb)
    stack(f, 380, yt, yb, [('R', 'R_2', '12 Ω'), ('L', 'X_{L2}', 'j9 Ω'), ('AC', 'E_2', '200∠90° V')], pos='right')
    f.comp('C', 620, yt, 780, yt, 'X_C', '−j8 Ω', pos='top'); f.wire((780, yt), (780, yt)); f.dot(780, yt); f.dot(780, yb)
    f.wire((620, yb), (780, yb))
    f.comp('Z', 780, yt, 780, yb, 'Z_L', '', pos='right')
    return f.svg('Network of question 7.07')


@fig('7.T1', 'qb2_7_t1', 'Reciprocity: a source in branch 1 giving a current in branch 2 gives the same current in branch 1 when moved to branch 2 (single source, linear bilateral network).')
def f7t1():
    f = Fig(1000, 300)
    for k, (xo, title, src_at, am_at) in enumerate([(30, 'Source in branch 1, ammeter in branch 2', 1, 2), (520, 'Source moved to branch 2, ammeter in branch 1', 2, 1)]):
        f.text(xo + 220, 30, title, 'l b ty')
        f.add(f'<rect x="{xo + 120}" y="90" width="200" height="130" rx="8" class="bx"/>'); f.text(xo + 220, 160, 'linear', 's m'); f.text(xo + 220, 178, 'bilateral network', 's m')
        for side, x in ((1, xo + 40), (2, xo + 400)):
            y1, y2 = 120, 200
            f.wire((x, y1), (xo + 120 if side == 1 else xo + 320, y1)); f.wire((x, y2), (xo + 120 if side == 1 else xo + 320, y2))
            kind = 'V' if (side == src_at) else 'Z'
            if side == src_at:
                f.comp('V', x, y2, x, y1, 'E', '', pos='left' if side == 1 else 'right')
            else:
                f.comp('Z', x, y2, x, y1, 'A', '', pos='left' if side == 1 else 'right')
                f.text(x, 160, 'I', 'l b ti') if False else None
        f.text(xo + 220, 260, ('I in branch 2' if src_at == 1 else 'I in branch 1') + '  (same value)', 's tg b')
    return f.svg('Reciprocity theorem')


# ====================================================================== category 8: filters and Bode plots
def lg(v):
    return math.log10(v)


def logaxes(f, x, y, w, h, lo, hi, ymin, ymax, ylab='', xlab='', xt=None, yt=None, gridx=True):
    """axes with a log10 x axis (x values are passed as log10(value)); axes drawn at the bottom and left edges."""
    ax = Axes(f, x, y, w, h, lg(lo), lg(hi), ymin, ymax)
    f.arrow(x - 4, y + h, x + w + 10, y + h, 'ax', 'fm', 8); f.arrow(x, y + h + 4, x, y - 10, 'ax', 'fm', 8)
    for v, lab in (xt or []):
        if gridx: f.line(ax.X(lg(v)), y, ax.X(lg(v)), y + h, 'gr')
        f.text(ax.X(lg(v)), y + h + 18, lab, 's m')
    for v, lab in (yt or []):
        f.line(x, ax.Y(v), x + w, ax.Y(v), 'gr' if v else 'sm')
        f.text(x - 8, ax.Y(v) + 4, lab, 's m', 'end')
    if ylab: f.text(x, y - 18, ylab, 's m', 'start')
    if xlab: f.text(x + w / 2, y + h + 40, xlab, 's m')
    return ax


def lcurve(ax, fn, cls, lo, hi, n=300):
    ax.curve(lambda t: fn(10 ** t), cls, n=n, x0=lg(lo), x1=lg(hi))


@fig('8.01', 'qb2_8_rc', 'The same $R=20$ kΩ and $C=1200$ pF make either filter: take the output across $C$ for the low-pass, across $R$ for the high-pass. $f_c=1/2\\pi RC=6631$ Hz.')
def f8rc():
    f = Fig(940, 300)
    for k, (xo, title, first, second) in enumerate([(40, 'Low-pass', ('R', 'R', '20 kΩ'), ('C', 'C', '1200 pF')), (500, 'High-pass', ('C', 'C', '1200 pF'), ('R', 'R', '20 kΩ'))]):
        yt, yb = 100, 230
        f.text(xo + 190, 36, title, 'l b ty')
        f.terminal(xo, yt, '', 'top'); f.terminal(xo, yb, '', 'bottom'); f.text(xo - 12, 170, 'v_i', 'tv b', 'end')
        f.comp(first[0], xo, yt, xo + 190, yt, first[1], first[2], pos='top'); f.wire((xo, yb), (xo + 340, yb))
        f.dot(xo + 190, yt); f.dot(xo + 190, yb)
        f.comp(second[0], xo + 190, yt, xo + 190, yb, second[1], second[2], pos='right')
        f.wire((xo + 190, yt), (xo + 340, yt)); f.terminal(xo + 340, yt, '', 'top'); f.terminal(xo + 340, yb, '', 'bottom'); f.text(xo + 354, 170, 'v_o', 'tv b', 'start')
    return f.svg('RC low-pass and high-pass filters')


_FC_X = [(0.01, '0.01'), (0.1, '0.1'), (1, '1'), (10, '10'), (100, '100')]


@fig('8.01', 'qb2_8_mag', 'Normalized magnitude plots against $f/f_c$ (log axis): both curves pass through $0.707$ at $f=f_c$ and are mirror images of each other.')
def f8mag():
    f = Fig(860, 340)
    ax = logaxes(f, 90, 50, 700, 220, 0.01, 100, -0.05, 1.12, ylab='|A_v|', xlab='f / f_c', xt=_FC_X, yt=[(0, '0'), (0.5, '0.5'), (0.707, '0.707'), (1, '1')])
    lcurve(ax, lambda r: 1 / math.sqrt(1 + r * r), 'si', 0.01, 100); lcurve(ax, lambda r: r / math.sqrt(1 + r * r), 'sv', 0.01, 100)
    ax.vline(0, 'sm dash'); ax.dot(0, 0.7071)
    f.text(ax.X(-1.4), ax.Y(1) - 8, 'low-pass', 's ti b'); f.text(ax.X(1.3), ax.Y(1) - 8, 'high-pass', 's tv b')
    f.text(ax.X(0) + 12, ax.Y(0.7071) - 12, '−3 dB point (f = f_c)', 's ty b', 'start')
    return f.svg('Normalized magnitude plots')


@fig('8.01', 'qb2_8_ph', 'Phase plots: the low-pass goes from $0^\\circ$ to $-90^\\circ$ (passing $-45^\\circ$ at $f_c$); the high-pass goes from $+90^\\circ$ to $0^\\circ$ (passing $+45^\\circ$ at $f_c$).')
def f8ph():
    f = Fig(860, 340)
    ax = logaxes(f, 90, 50, 700, 220, 0.01, 100, -100, 100, ylab='phase (°)', xlab='f / f_c', xt=_FC_X, yt=[(-90, '−90°'), (-45, '−45°'), (0, '0°'), (45, '45°'), (90, '90°')])
    lcurve(ax, lambda r: -math.degrees(math.atan(r)), 'si', 0.01, 100); lcurve(ax, lambda r: 90 - math.degrees(math.atan(r)), 'sv', 0.01, 100)
    ax.vline(0, 'sm dash'); ax.dot(0, -45); ax.dot(0, 45)
    f.text(ax.X(-1.5), ax.Y(-20), 'low-pass', 's ti b'); f.text(ax.X(1.5), ax.Y(60), 'high-pass', 's tv b')
    return f.svg('Phase plots of the RC filters')


fig('8.02', 'qb2_8_rc', 'The same $R=20$ kΩ and $C=1200$ pF make either filter: output across $C$ for the low-pass, across $R$ for the high-pass.')(f8rc)
fig('8.02', 'qb2_8_mag', 'Normalized magnitude plots against $f/f_c$ (log axis).')(f8mag)
fig('8.02', 'qb2_8_ph', 'Phase plots of the two filters.')(f8ph)
fig('8.04', 'qb2_8_rc', 'The two filters made from $R=20$ kΩ and $C=1200$ pF.')(f8rc)
fig('8.04', 'qb2_8_mag', 'Normalized magnitude plots against $f/f_c$ (log axis).')(f8mag)


@fig('8.03', 'qb2_8_03', 'The designed low-pass filter ($R=1.6$ kΩ, $C=0.1$ μF, $f_c\\approx995$ Hz) and its magnitude response in decibels.')
def f803():
    f = Fig(960, 320)
    yt, yb = 100, 230
    f.terminal(60, yt, '', 'top'); f.terminal(60, yb, '', 'bottom'); f.text(48, 170, 'v_i', 'tv b', 'end')
    f.comp('R', 60, yt, 220, yt, 'R', '1.6 kΩ', pos='top'); f.wire((60, yb), (330, yb)); f.dot(220, yt); f.dot(220, yb)
    f.comp('C', 220, yt, 220, yb, 'C', '0.1 μF', pos='right'); f.wire((220, yt), (330, yt))
    f.terminal(330, yt, '', 'top'); f.terminal(330, yb, '', 'bottom'); f.text(344, 170, 'v_o', 'tv b', 'start')
    ax = logaxes(f, 490, 50, 410, 190, 10, 100000, -40, 5, ylab='|A_v| (dB)', xlab='f (Hz)', xt=[(10, '10'), (100, '100'), (1000, '1k'), (10000, '10k'), (100000, '100k')], yt=[(0, '0'), (-3, '−3'), (-20, '−20'), (-40, '−40')])
    fc = 1 / (2 * math.pi * 1600 * 0.1e-6)
    lcurve(ax, lambda fr: -10 * math.log10(1 + (fr / fc) ** 2), 'si', 10, 100000)
    ax.dot(lg(fc), -3.01); ax.vline(lg(fc), 'sm dash')
    f.text(ax.X(lg(fc)) + 10, ax.Y(-3) - 10, 'f_c ≈ 995 Hz, −3 dB', 's ty b', 'start')
    return f.svg('Low-pass filter design for question 8.03')


def _bode_two(Hfn, K_db, zeros, poles, mag_ranges, title, w_lo, w_hi, ymin, ymax, ph_min, ph_max, ph_ticks, fixed_zero_origin=0):
    """magnitude (dB) and phase panels for a rational H with real poles/zeros (corner frequencies) and zeros at the origin."""
    f = Fig(940, 640)
    decades = [(10 ** k, ('10' + '⁻' * (k < 0) + str(abs(k)).translate(str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹'))) if k else '1') for k in range(int(math.log10(w_lo)), int(math.log10(w_hi)) + 1)]
    ax = logaxes(f, 90, 40, 760, 220, w_lo, w_hi, ymin, ymax, ylab='|H| (dB)', xt=decades, yt=mag_ranges)

    def asym_mag(w):
        v = K_db + 20 * fixed_zero_origin * math.log10(w)
        for z in zeros: v += 20 * math.log10(max(1.0, w / z))
        for p in poles: v -= 20 * math.log10(max(1.0, w / p))
        return v
    lcurve(ax, asym_mag, 'sg dash', w_lo, w_hi, 400)
    lcurve(ax, lambda w: 20 * math.log10(abs(Hfn(w))), 'sv', w_lo, w_hi, 400)
    for c in zeros + poles:
        ax.vline(lg(c), 'sm dash')
    ax2 = logaxes(f, 90, 350, 760, 220, w_lo, w_hi, ph_min, ph_max, ylab='phase (°)', xlab='ω (rad/s)', xt=decades, yt=ph_ticks)

    def asym_ph(w):
        v = 90.0 * fixed_zero_origin
        for z in zeros: v += 45 * min(2, max(0, math.log10(w / z) + 1))
        for p in poles: v -= 45 * min(2, max(0, math.log10(w / p) + 1))
        return v
    lcurve(ax2, asym_ph, 'sg dash', w_lo, w_hi, 400)
    lcurve(ax2, lambda w: math.degrees(cmath.phase(Hfn(w))), 'si', w_lo, w_hi, 400)
    f.text(480, 14, title, 'l b ty')
    f.text(ax.X(lg(w_hi)) - 6, ax.Y(ymax) + 16, '- - straight-line sketch', 's tg b', 'end'); f.text(ax.X(lg(w_hi)) - 6, ax.Y(ymax) + 34, '— actual |H|', 's tv b', 'end')
    f.text(ax2.X(lg(w_hi)) - 6, ax2.Y(ph_max) + 16, '- - straight-line sketch', 's tg b', 'end'); f.text(ax2.X(lg(w_hi)) - 6, ax2.Y(ph_max) + 34, '— actual phase', 's ti b', 'end')
    return f, ax, ax2


import cmath


@fig('8.05', 'qb2_8_05', 'Bode plots of $H(\\omega)=\\dfrac{200j\\omega}{(2+j\\omega)(10+j\\omega)}$: zero at the origin (+20 dB/dec), poles at 2 and 10 rad/s. Gold: straight-line sketch; colour: exact.')
def f805():
    H = lambda w: 200j * w / ((2 + 1j * w) * (10 + 1j * w))
    f, ax, ax2 = _bode_two(H, 20.0, [], [2.0, 10.0], [(-20, '−20'), (0, '0'), (20, '20'), (40, '40')], 'Bode plots of H(ω) = 200jω / ((2 + jω)(10 + jω))', 0.1, 1000, -45, 40, -100, 100,
                           [(-90, '−90°'), (-45, '−45°'), (0, '0°'), (45, '45°'), (90, '90°')], fixed_zero_origin=1)
    return f.svg('Bode plots of question 8.05')


@fig('8.06', 'qb2_8_06', 'Bode plots of $H(\\omega)=\\dfrac{10}{(1+j\\omega)(10+j\\omega)}$: constant 0 dB, poles at 1 and 10 rad/s (−20 dB/dec, then −40 dB/dec).')
def f806():
    H = lambda w: 10 / ((1 + 1j * w) * (10 + 1j * w))
    f, ax, ax2 = _bode_two(H, 0.0, [], [1.0, 10.0], [(-80, '−80'), (-60, '−60'), (-40, '−40'), (-20, '−20'), (0, '0')], 'Bode plots of H(ω) = 10 / ((1 + jω)(10 + jω))', 0.1, 1000, -90, 6, -200, 20,
                           [(-180, '−180°'), (-135, '−135°'), (-90, '−90°'), (-45, '−45°'), (0, '0°')])
    return f.svg('Bode plots of question 8.06')


@fig('8.07', 'qb2_8_07', 'The band-pass filter of 8.07: a high-pass section ($C_1$, $R_1$) followed by a low-pass section ($R_2$, $C_2$).')
def f807():
    f = Fig(940, 300)
    yt, yb = 100, 230
    f.terminal(50, yt, '', 'top'); f.terminal(50, yb, '', 'bottom'); f.text(38, 170, 'v_i', 'tv b', 'end')
    f.comp('C', 50, yt, 210, yt, 'C_1', '1500 pF', pos='top'); f.wire((50, yb), (600, yb)); f.dot(210, yt); f.dot(210, yb)
    f.comp('R', 210, yt, 210, yb, 'R_1', '1 kΩ', pos='right')
    f.comp('R', 210, yt, 430, yt, 'R_2', '40 kΩ', pos='top'); f.dot(430, yt); f.dot(430, yb)
    f.comp('C', 430, yt, 430, yb, 'C_2', '4 pF', pos='right')
    f.wire((430, yt), (600, yt)); f.terminal(600, yt, '', 'top'); f.terminal(600, yb, '', 'bottom'); f.wire((430, yb), (600, yb)) if False else None
    f.text(614, 170, 'v_o', 'tv b', 'start')
    f.text(210, 280, 'high-pass: f₁ = 1/(2πR₁C₁) = 106.1 kHz', 's ty b', 'start') if False else None
    return f.svg('Band-pass filter of question 8.07')


@fig('8.07', 'qb2_8_07r', 'Response sketched from the two critical frequencies only: $+20$ dB/decade up to $f_1=106.1$ kHz, flat between $f_1$ and $f_2=994.7$ kHz, then $-20$ dB/decade. The smooth curve is the exact product of the two sections.')
def f807r():
    f = Fig(940, 340)
    f1, f2 = 106.1e3, 994.7e3
    ax = logaxes(f, 90, 50, 760, 220, 1e4, 1e7, -45, 6, ylab='|V_o / V_i| (dB)', xlab='f (Hz)', xt=[(1e4, '10k'), (1e5, '100k'), (1e6, '1M'), (1e7, '10M')], yt=[(-40, '−40'), (-20, '−20'), (-3, '−3'), (0, '0')])
    sk = lambda fr: (0 if f1 <= fr <= f2 else (20 * math.log10(fr / f1) if fr < f1 else -20 * math.log10(fr / f2)))
    ex = lambda fr: 20 * math.log10((fr / f1) / math.sqrt(1 + (fr / f1) ** 2) / math.sqrt(1 + (fr / f2) ** 2))
    lcurve(ax, sk, 'sg dash', 1e4, 1e7, 500); lcurve(ax, ex, 'sv', 1e4, 1e7, 500)
    ax.vline(lg(f1), 'sm dash'); ax.vline(lg(f2), 'sm dash')
    f.text(ax.X(lg(f1)), ax.Y(6) + 12, 'f₁ = 106.1 kHz', 's ty b'); f.text(ax.X(lg(f2)), ax.Y(6) + 12, 'f₂ = 994.7 kHz', 's ty b')
    f.text(ax.X(lg(3e5)), ax.Y(-8), 'pass-band', 's tg b')
    return f.svg('Band-pass response of question 8.07')


@fig('8.08', 'qb2_8_08', 'The series RLC band-stop filter of 8.08 ($R=250$ Ω, $L=1$ mH, $C=40$ pF): the output is taken across the series $L$–$C$ branch, which is a short at resonance.')
def f808():
    f = Fig(900, 300)
    yt, yb = 100, 230
    f.terminal(50, yt, '', 'top'); f.terminal(50, yb, '', 'bottom'); f.text(38, 170, 'v_i', 'tv b', 'end')
    f.comp('R', 50, yt, 210, yt, 'R', '250 Ω', pos='top'); f.dot(210, yt); f.dot(210, yb); f.wire((50, yb), (360, yb))
    stack(f, 210, yt, yb, [('L', 'L', '1 mH'), ('C', 'C', '40 pF')], pos='right')
    f.wire((210, yt), (360, yt)); f.terminal(360, yt, '', 'top'); f.terminal(360, yb, '', 'bottom'); f.wire((210, yb), (360, yb)) if False else None
    f.text(374, 170, 'v_o', 'tv b', 'start')
    return f.svg('Band-stop filter of question 8.08')


@fig('8.08', 'qb2_8_08r', 'Response of the band-stop filter: a notch at $f_0=795.8$ kHz with half-power points at $776.1$ and $815.9$ kHz (bandwidth $39.79$ kHz, $Q=20$).')
def f808r():
    f = Fig(940, 340)
    R, L, C = 250.0, 1e-3, 40e-12
    f0 = 1 / (2 * math.pi * math.sqrt(L * C))
    def H(fr):
        w = 2 * math.pi * fr; X = w * L - 1 / (w * C)
        return abs(X) / math.sqrt(R * R + X * X)
    ax = Axes(f, 90, 50, 760, 220, 700, 900, -0.05, 1.1)
    ax.frame(xlabel='', ylabel='')
    for fr in (700, 750, 800, 850, 900):
        f.line(ax.X(fr), 50, ax.X(fr), 270, 'gr'); f.text(ax.X(fr), 288, str(fr), 's m')
    for v in (0, 0.5, 1.0):
        f.line(90, ax.Y(v), 850, ax.Y(v), 'gr'); f.text(82, ax.Y(v) + 4, f'{v:g}', 's m', 'end')
    f.text(470, 316, 'f (kHz)', 's m'); f.text(90, 36, '|v_o / v_i|', 's m', 'start')
    ax.curve(lambda fk: H(fk * 1e3), 'sv', 600)
    ax.hline(0.7071, 'sm dash')
    b = R / (2 * math.pi * L); f1 = -b / 2 + math.sqrt((b / 2) ** 2 + f0 ** 2); f2 = b / 2 + math.sqrt((b / 2) ** 2 + f0 ** 2)
    for fr, lab in ((f1, '776.1'), (f0, '795.8'), (f2, '815.9')):
        ax.vline(fr / 1e3, 'sy dash'); ax.dot(fr / 1e3, H(fr), 'fy')
    f.text(ax.X(f0 / 1e3), ax.Y(0.0) - 8, 'f₀', 's ty b'); f.text(ax.X(f1 / 1e3) - 10, ax.Y(0.7071) + 18, 'f₁ = 776.1', 's ty b', 'end'); f.text(ax.X(f2 / 1e3) + 10, ax.Y(0.7071) + 18, 'f₂ = 815.9', 's ty b', 'start')
    f.text(ax.X(f0 / 1e3), ax.Y(0.3), '', 's tg b'); f.text(ax.X(850), ax.Y(0.3), 'stop-band: v_o small near f₀', 's tg b')
    f.text(850, ax.Y(0.7071) - 6, '0.707', 's m', 'end')
    return f.svg('Band-stop response of question 8.08')


@fig('8.09', 'qb2_8_09', 'The circuit of 8.09: the source current splits between the $4\\ \\Omega+2$ H branch and the 0.5 F capacitor; $I_o$ is the capacitor current.')
def f809():
    f = Fig(900, 340)
    yt, yb = 90, 260
    f.wire((120, yt), (560, yt)); f.wire((120, yb), (560, yb))
    f.comp('I', 120, yb, 120, yt, 'I_s', '', pos='left')
    f.dot(330, yt); f.dot(330, yb); stack(f, 330, yt, yb, [('R', '4 Ω', ''), ('L', '2 H', '')], pos='right')
    f.dot(560, yt); f.dot(560, yb); f.comp('C', 560, yt, 560, yb, '0.5 F', '', pos='right')
    f.cur(530, 120, 530, 170, 'I_o', lpos=(-24, 0), cls='ti')
    return f.svg('Circuit of question 8.09')


@fig('8.09', 'qb2_8_09pz', 'Poles and zeros of $I_o/I_s=\\dfrac{s(s+2)}{(s+1)^2}$ in the $s$-plane: zeros at $s=0$ and $s=-2$ (circles), a double pole at $s=-1$ (cross).')
def f809pz():
    f = Fig(700, 320)
    ox, oy, sc = 480, 160, 80
    f.arrow(70, oy, 650, oy, 'ax', 'fm', 8); f.arrow(ox, 290, ox, 24, 'ax', 'fm', 8); f.text(656, oy + 4, 'σ', 's m', 'start'); f.text(ox + 8, 22, 'jω', 's m', 'start')
    for v in (-4, -3, -2, -1, 0):
        f.line(ox + v * sc, oy - 4, ox + v * sc, oy + 4, 'ax'); f.text(ox + v * sc, oy + 22, str(v), 's m')
    for v in (0, -2):
        f.circle(ox + v * sc, oy, 8, 'sg fs') if False else f.circle(ox + v * sc, oy, 8, 'w fs')
    f.line(ox - sc - 8, oy - 8, ox - sc + 8, oy + 8, 'sv'); f.line(ox - sc - 8, oy + 8, ox - sc + 8, oy - 8, 'sv')
    f.text(ox - sc, oy - 22, 'double pole', 's tv b'); f.text(ox - 2 * sc, oy - 22, 'zero', 's tg b'); f.text(ox, oy - 22, 'zero', 's tg b', 'middle')
    return f.svg('Pole-zero plot of question 8.09')


@fig('8.T1', 'qb2_8_t1', 'A band-pass filter passes a band around its centre frequency and rejects both sides; a band-stop filter does the opposite, rejecting a band and passing everything outside it.')
def f8t1():
    f = Fig(960, 320)
    for k, (xo, title, fn) in enumerate([(60, 'Band-pass', lambda x: 1 / math.sqrt(1 + (4 * (x - 5)) ** 2 / 1.0)), (520, 'Band-stop', lambda x: 1 - 1 / math.sqrt(1 + (4 * (x - 5)) ** 2 / 1.0) * 0.97)]):
        ax = Axes(f, xo, 60, 360, 190, 0, 10, -0.05, 1.15)
        ax.frame(xlabel='f', ylabel='|H|')
        ax.curve(fn, 'sv', 400)
        ax.hline(0.7071, 'sm dash')
        ax.vline(5, 'sy dash'); f.text(ax.X(5), 272, 'f₀', 's ty b')
        f.text(xo + 180, 34, title, 'l b ty')
        f.text(xo + 180, 300, 'passes the band' if k == 0 else 'rejects the band', 's tg b')
    return f.svg('Band-pass versus band-stop responses')


# ====================================================================== category 9: transformers
def coil(f, x, y1, y2, n=5, side=1, cls='w'):
    """vertical winding of n loops between y1 and y2 bulging to the side (+1 right, -1 left)."""
    h = (y2 - y1) / n
    d = f'M{x} {y1}'
    for k in range(n):
        d += f' a{h / 2:.1f} {h / 2:.1f} 0 0 {1 if side > 0 else 0} 0 {h:.1f}'
    f.path(d, cls)


def xfmr(f, xc, y1, y2, core=True, gap=22, n=5, pl='', sl='', nlab=('', ''), core_label=''):
    """two windings facing each other with (optionally) core lines between them; terminals at y1 (top) and y2 (bottom)."""
    xp, xs = xc - gap, xc + gap
    cy1, cy2 = y1 + 20, y2 - 20
    f.wire((xp, y1), (xp, cy1)); f.wire((xp, cy2), (xp, y2)); f.wire((xs, y1), (xs, cy1)); f.wire((xs, cy2), (xs, y2))
    coil(f, xp, cy1, cy2, n, +1); coil(f, xs, cy1, cy2, n, -1)
    if core:
        f.line(xc - 4, cy1 - 6, xc - 4, cy2 + 6, 'w'); f.line(xc + 4, cy1 - 6, xc + 4, cy2 + 6, 'w')
    if nlab[0]: f.text(xp - 22, (cy1 + cy2) / 2 + 5, nlab[0], 'l b ty', 'end')
    if nlab[1]: f.text(xs + 22, (cy1 + cy2) / 2 + 5, nlab[1], 'l b ty', 'start')
    return xp, xs


@fig('9.01', 'qb2_9_01', 'The circuit of 9.01: a source with $R_p=4$ Ω and $jX_p=j8$ Ω in series on the primary side, a 4 : 1 ideal transformer, and $R_s=1$ Ω, $jX_s=j2$ Ω in series with the 20 Ω load on the secondary side.')
def f901():
    f = Fig(1000, 340)
    yt, yb = 90, 260
    f.comp('AC', 70, yb, 70, yt, 'V_g', '', pos='left'); f.text(56, 160, '+', 'l b', 'end')
    f.comp('R', 70, yt, 200, yt, 'R_p', '4 Ω', pos='top'); f.comp('L', 200, yt, 330, yt, 'X_p', 'j8 Ω', pos='top')
    f.wire((330, yt), (400, yt)); f.wire((70, yb), (400, yb))
    xfmr(f, 430, yt, yb, nlab=('N_p', 'N_s'))
    f.text(430, yt - 16, '4 : 1', 'l b ty')
    f.wire((452, yt), (520, yt)); f.comp('R', 520, yt, 640, yt, 'R_s', '1 Ω', pos='top'); f.comp('L', 640, yt, 760, yt, 'X_s', 'j2 Ω', pos='top')
    f.wire((760, yt), (880, yt)); f.wire((452, yb), (880, yb)); f.dot(880, yt); f.dot(880, yb)
    f.comp('R', 880, yt, 880, yb, 'R_L', '20 Ω', pos='right')
    f.text(850, 160, 'v_L', 'tv b', 'end'); f.text(852, 130, '+', 'l b', 'end'); f.text(852, 215, '−', 'l b', 'end')
    return f.svg('Circuit of question 9.01')


@fig('9.01', 'qb2_9_01e', 'Equivalent circuit referred to the primary: every secondary impedance is multiplied by $a^2=16$, so the transformer disappears: $R_e=20$ Ω, $X_e=40$ Ω and the load becomes $a^2R_L=320$ Ω.')
def f901e():
    c = sw_loop(('AC', 'V_g', '', 1), [('R', 'R_e', '20 Ω'), ('L', 'X_e', 'j40 Ω'), ('R', 'a²R_L', '320 Ω')], h=250, span=150)
    c.f.text(94 - 6, 150, '+', 'l b', 'end') if False else None
    return c.svg('Equivalent circuit referred to the primary')


@fig('9.02', 'qb2_9_02', 'The iron-core transformer of 9.02: 200 V, 60 Hz on the primary ($N_p=50$ turns) and 2400 V on the secondary. The same flux links both windings.')
def f902():
    f = Fig(900, 360)
    # rectangular core
    f.add('<rect x="320" y="70" width="260" height="210" rx="4" class="bx" style="stroke-width:14" fill="none"/>')
    yt, yb = 120, 230
    for x, side, lab, col in ((320, 1, 'N_p = 50', 'tv'), (580, -1, 'N_s = ?', 'ti')):
        coil(f, x + (-7 if side > 0 else 7), yt, yb, 5, -side if False else (-1 if side > 0 else 1))
    f.text(284, 180, 'N_p = 50', 'l b tv', 'end'); f.text(618, 180, 'N_s = ?', 'l b ti', 'start')
    f.text(450, 178, 'Φ', 'l b ty'); f.arc_arrow(450, 175, 45, 120, 420, 'sy', 'fy') if False else None
    f.arrow(380, 108, 520, 108, 'sy', 'fy', 8) if False else None
    f.text(450, 330, 'common flux Φ_m links both windings', 's m')
    # primary source
    f.wire((130, 120), (306, 120)); f.wire((130, 230), (306, 230))
    f.comp('AC', 130, 230, 130, 120, 'V_p', '200 V, 60 Hz', pos='left'); f.text(116, 150, '+', 'l b', 'end') if False else None
    f.wire((594, 120), (780, 120)); f.wire((594, 230), (780, 230))
    f.circle(780, 120, 4, 'w fs'); f.circle(780, 230, 4, 'w fs'); f.text(796, 180, 'V_s = 2400 V', 'l b ti', 'start')
    return f.svg('Iron-core transformer of question 9.02')


@fig('9.03', 'qb2_9_03', 'The air-core (loosely coupled) transformer of 9.03: $L_p=50$ mH, $N_p=20$, $N_s=80$, coupling coefficient $k=0.8$, mutual inductance $M=80$ mH.')
def f903():
    f = Fig(900, 340)
    yt, yb = 90, 250
    xp, xs = 380, 520
    f.wire((140, yt), (xp, yt)); f.wire((140, yb), (xp, yb)); f.wire((xs, yt), (760, yt)); f.wire((xs, yb), (760, yb))
    f.comp('AC', 140, yb, 140, yt, 'e', '', pos='left')
    coil(f, xp, yt, yb, 6, +1); coil(f, xs, yt, yb, 6, -1)
    f.text(xp - 20, 172, 'L_p, N_p = 20', 'l b tv', 'end'); f.text(xs + 20, 172, 'L_s, N_s = 80', 'l b ti', 'start')
    f.arrow2(xp + 14, 170, xs - 14, 170, 'sy', 'fy') if hasattr(f, 'arrow2') else None
    f.text(450, 150, 'M = k√(L_p L_s)', 's ty b'); f.text(450, 196, 'k = 0.8', 's ty b')
    f.circle(760, yt, 4, 'w fs'); f.circle(760, yb, 4, 'w fs'); f.text(776, 175, 'e_s', 'l b ti', 'start')
    f.text(110, 175, 'e_p', 'l b tv', 'end') if False else None
    return f.svg('Air-core transformer of question 9.03')


@fig('9.T1', 'qb2_9_t1', 'Where the power goes in a transformer: the copper loss $I^2R$ in the windings (varies with load) and the core loss (hysteresis plus eddy currents, fixed by the supply voltage and frequency).')
def f9t1():
    f = Fig(1000, 380)
    f.text(250, 30, 'Power flow', 'l b ty')
    for x, y, w, h, t, c in [(40, 120, 150, 70, 'input power', 'tv'), (420, 120, 150, 70, 'output power', 'tg')]:
        f.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="bx"/>'); f.text(x + w / 2, y + 42, t, f'l b {c}')
    f.arrow(190, 155, 420, 155, 'ax', 'fm', 9)
    f.arrow(250, 155, 250, 240, 'sr', 'fr', 8); f.arrow(360, 155, 360, 240, 'sr', 'fr', 8)
    f.text(250, 262, 'copper loss', 'l b tr'); f.text(250, 282, 'I²R in windings', 's m'); f.text(250, 300, '(rises with load)', 's m')
    f.text(360, 262, 'core loss', 'l b tr', 'start') if False else None
    f.text(385, 262, 'core loss', 'l b tr'); f.text(385, 282, 'hysteresis + eddy', 's m'); f.text(385, 300, '(fixed at rated V, f)', 's m')
    # hysteresis loop
    ax = Axes(f, 650, 70, 300, 220, -2.2, 2.2, -1.2, 1.2)
    ax.frame(xlabel='H', ylabel='B')
    ax.curve(lambda h: math.tanh(2.2 * (h - 0.5)), 'sv', 240, x0=-2.0, x1=2.0); ax.curve(lambda h: math.tanh(2.2 * (h + 0.5)), 'si', 240, x0=-2.0, x1=2.0)
    f.text(800, 36, 'hysteresis loop', 'l b ty'); f.text(800, 320, 'area of the loop = energy lost per cycle', 's m')
    f.text(800, 342, 'eddy currents: reduced by thin laminations', 's m')
    return f.svg('Transformer loss mechanisms')


# ====================================================================== theory figures for the theorems
def _netbox(f, x, y, w, h, t='linear network'):
    f.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="bx"/>'); f.text(x + w / 2, y + h / 2 + 5, t, 's m')


@fig('7.T3', 'qb2_7_t3', "Thévenin's theorem: everything behind two terminals is replaced by one voltage source $E_{Th}$ (the open-circuit voltage) in series with one impedance $Z_{Th}$ (seen with the sources switched off).")
def f7t3():
    f = Fig(960, 300)
    _netbox(f, 60, 90, 220, 130, 'linear network with sources')
    f.wire((280, 120), (360, 120)); f.wire((280, 190), (360, 190)); f.terminal(360, 120, 'a', 'top'); f.terminal(360, 190, 'b', 'bottom')
    f.text(470, 160, '≡', 'l b ty')
    f.text(160, 50, 'any linear circuit', 's ty b')
    f.comp('AC', 570, 210, 570, 100, 'E_{Th}', '', pos='left')
    f.wire((570, 100), (610, 100)); f.comp('Z', 610, 100, 750, 100, 'Z_{Th}', '', pos='top'); f.wire((750, 100), (810, 100)); f.wire((570, 210), (810, 210))
    f.terminal(810, 100, 'a', 'top'); f.terminal(810, 210, 'b', 'bottom')
    f.text(690, 160, 'E_{Th} = open-circuit voltage', 's tv b'); f.text(690, 182, 'Z_{Th} = impedance looking in, sources off', 's tg b')
    return f.svg("Thévenin's theorem")


fig('7.T2', 'qb2_7_t3', "Thévenin equivalent: the whole network behind $a$–$b$ becomes $E_{Th}$ in series with $Z_{Th}$.")(f7t3)


@fig('7.T4', 'qb2_7_t4', 'Substitution theorem: if the voltage across (or current through) a branch is known, the branch can be replaced by an ideal source of that voltage (or current) without changing any other voltage or current in the network.')
def f7t4():
    f = Fig(960, 320)
    yt, yb = 90, 240
    for k, (xo, title) in enumerate([(40, 'original network'), (520, 'branch replaced by a source')]):
        f.text(xo + 190, 36, title, 'l b ty')
        f.comp('AC', xo + 30, yb, xo + 30, yt, '', '', pos='left'); f.wire((xo + 30, yt), (xo + 110, yt)); f.wire((xo + 30, yb), (xo + 340, yb))
        f.comp('R', xo + 110, yt, xo + 230, yt, 'R_1', '', pos='top'); f.wire((xo + 230, yt), (xo + 340, yt))
        f.dot(xo + 230, yt); f.dot(xo + 230, yb); f.comp('R', xo + 230, yt, xo + 230, yb, 'R_2', '', pos='left')
        f.dot(xo + 340, yt); f.dot(xo + 340, yb)
        if k == 0:
            f.comp('Z', xo + 340, yt, xo + 340, yb, 'Z', '', pos='right')
        else:
            f.comp('V', xo + 340, yb, xo + 340, yt, 'V_Z', '', pos='right')
    f.text(250, 290, 'voltage across Z is V_Z, current through it is I_Z', 's m')
    f.text(730, 290, 'same V_Z across the source: all other voltages and currents are unchanged', 's m')
    return f.svg('Substitution theorem')


@fig('7.T5', 'qb2_7_t5', "Millman's theorem: several parallel branches, each a source $E_k$ in series with $Z_k$, are equivalent to one source $E_{eq}=\\sum E_kY_k\\big/\\sum Y_k$ in series with $Z_{eq}=1/\\sum Y_k$ (with $Y_k=1/Z_k$).")
def f7t5():
    f = Fig(1000, 320)
    yt, yb = 80, 250
    f.wire((90, yt), (350, yt)); f.wire((90, yb), (350, yb))
    for x, i in ((90, 1), (230, 2), (350, 3)):
        f.dot(x, yt); f.dot(x, yb)
        if i == 3:
            f.text(x + 36, 165, '…', 'l b'); continue
        stack(f, x, yt, yb, [('Z', f'Z_{i}', ''), ('AC', f'E_{i}', '')], pos='right')
    f.wire((350, yt), (350, yt)); f.text(440, 168, '≡', 'l b ty')
    f.comp('AC', 560, yb, 560, yt, 'E_{eq}', '', pos='left'); f.wire((560, yt), (610, yt)); f.comp('Z', 610, yt, 750, yt, 'Z_{eq}', '', pos='top'); f.wire((750, yt), (800, yt)); f.wire((560, yb), (800, yb))
    f.terminal(800, yt, 'a', 'top'); f.terminal(800, yb, 'b', 'bottom')
    f.text(820, 166, 'E_{eq} = Σ E_k Y_k / Σ Y_k', 's ty b', 'start'); f.text(820, 190, 'Z_{eq} = 1 / Σ Y_k', 's ty b', 'start')
    return f.svg("Millman's theorem")
