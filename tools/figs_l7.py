import math
from svglib import Fig, Axes, text

L10 = math.log10


# ------------------------------------------------------------------ helpers
def _box(ax, xticks, yticks, xlabel='', ylabel='', gx=None, gy=None, ysuffix=''):
    """boxed plot with grid; xticks / yticks are lists of (value, label)"""
    f = ax.f
    for v, _ in xticks:
        f.line(ax.X(v), ax.y, ax.X(v), ax.y + ax.h, 'gr')
    for v, _ in yticks:
        f.line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), 'gr')
    f.rect(ax.x, ax.y, ax.w, ax.h, 'ax fn', 0)
    for v, lab in xticks:
        f.text(ax.X(v), ax.y + ax.h + 16, lab, 's m')
    for v, lab in yticks:
        f.text(ax.x - 8, ax.Y(v) + 4, lab, 's m', 'end')
    if xlabel:
        f.text(ax.x + ax.w / 2, ax.y + ax.h + 34, xlabel, 's m')
    if ylabel:
        f.text(ax.x - 4, ax.y - 12, ylabel, 's m', 'end')


def _clip(ax, fn, cls, n=300):
    ax.curve(fn, cls, n=n)


def _cc(ax, fn, cls, n=600):
    runs, cur = [], []
    for k in range(n + 1):
        x = ax.xmin + (ax.xmax - ax.xmin) * k / n
        y = fn(x)
        if ax.ymin - 1e-9 <= y <= ax.ymax + 1e-9:
            cur.append((x, y))
        elif cur:
            runs.append(cur); cur = []
    if cur: runs.append(cur)
    for r in runs:
        if len(r) > 1: _poly(ax, r, cls)


def _poly(ax, pts, cls):
    d = 'M' + ' L'.join(f'{ax.X(x):.1f} {ax.Y(y):.1f}' for x, y in pts)
    ax.f.add(f'<path d="{d}" class="{cls}"/>')


def _dec_ticks(lo, hi, unit='', base=''):
    out = []
    for e in range(lo, hi + 1):
        out.append((e, f'{10 ** e:g}' + unit if not base else (base if e == 0 else (f'{10 ** e:g}{base}' if e > 0 else f'{10 ** e:g}{base}'))))
    return out


# ------------------------------------------------------------------ 1. decibels
def db_scale():
    f = Fig(900, 410)
    ax = Axes(f, 80, 50, 440, 260, -2, 3, -45, 65)
    xt = [(-2, '0.01'), (-1, '0.1'), (0, '1'), (1, '10'), (2, '100'), (3, '1000')]
    yt = [(-40, '−40'), (-20, '−20'), (0, '0'), (20, '20'), (40, '40'), (60, '60')]
    _box(ax, xt, yt, 'voltage ratio  V_out / V_in  (log scale)', 'dB')
    ax.curve(lambda x: 20 * x, 'sv', n=20)
    pts = [(0.1, -20), (0.5, -6.02), (0.7071, -3.01), (1, 0), (2, 6.02), (10, 20), (100, 40), (1000, 60)]
    for r, d in pts:
        ax.dot(L10(r), d, 'fy', 4.5)
    ax.label(L10(0.5), -6.02, '½ → −6 dB', 's b ty', 'end', -8, 4)
    ax.label(L10(0.7071), -3.01, '0.707 → −3 dB', 's b ty', 'start', 12, 18)
    ax.label(L10(2), 6.02, '2 → +6 dB', 's b ty', 'end', -8, -4)
    ax.label(1, 20, '10 → +20 dB', 's b ty', 'end', -8, -4)
    ax.label(2, 40, '100 → +40 dB', 's b ty', 'end', -8, -4)
    f.rect(560, 50, 310, 260, 'bxg', 10)
    f.text(715, 80, 'Three facts that cover most problems', 's b ty')
    rows = ['dB = 20 log₁₀ (V₂ / V₁)', 'dB = 10 log₁₀ (P₂ / P₁)', '', '×10 in voltage  =  +20 dB', '×2 in voltage  =  +6 dB', '×0.707  =  −3 dB  (half power)', '',
            'Gains multiply,  so  dB add:', '20 dB + (−6 dB) + 12 dB = 26 dB']
    for i, t in enumerate(rows):
        if t:
            f.text(715, 112 + 24 * i, t, 's b' if i in (0, 1, 8) else 's')
    f.text(450, 392, 'On a log axis the decibel scale is a straight line: every factor of 10 in voltage is the same 20 dB step', 's m')
    return f.svg('Decibels against voltage ratio: a straight line on a logarithmic axis, with the landmark values marked')


# ------------------------------------------------------------------ 2. the four filter types
def _lp(u): return 1 / math.sqrt(1 + u * u)
def _hp(u): return u / math.sqrt(1 + u * u)
def _bp(u, q=1.5): return 1 / math.sqrt(1 + q * q * (u - 1 / u) ** 2)
def _bs(u, q=1.5):
    t = q * (u - 1 / u)
    return abs(t) / math.sqrt(1 + t * t)


def filter_types():
    f = Fig(900, 500)
    _q = 1.5
    FM = [(L10(-1 / (2 * _q) + math.sqrt(1 + 1 / (4 * _q * _q))), 'f₁'), (L10(1 / (2 * _q) + math.sqrt(1 + 1 / (4 * _q * _q))), 'f₂')]
    specs = [(60, 40, 'Low-pass', lambda x: _lp(10 ** x), [(0, 'f_c')], 'passes low f, blocks high f'),
             (500, 40, 'High-pass', lambda x: _hp(10 ** x), [(0, 'f_c')], 'blocks low f, passes high f'),
             (60, 285, 'Band-pass', lambda x: _bp(10 ** x), FM, 'passes a band, blocks both sides'),
             (500, 285, 'Band-stop (notch)', lambda x: _bs(10 ** x), FM, 'blocks a band, passes both sides')]
    for x0, y0, title, fn, marks, note in specs:
        ax = Axes(f, x0, y0 + 20, 330, 130, -2, 2, 0, 1.12)
        _box(ax, [(-2, ''), (-1, ''), (0, ''), (1, ''), (2, '')], [(0, '0'), (0.707, '0.707'), (1, '1')], '', 'V_o / V_{in}')
        ax.hline(0.7071, 'sy dash')
        ax.curve(fn, 'sv', n=300)
        for xv, lab in marks:
            ax.vline(xv, 'sy dash', 0, 0.7071)
            f.text(ax.X(xv), ax.y + ax.h + 16, lab, 's b ty')
        f.text(ax.x + ax.w / 2, y0 + 10, title, 'b ty')
        f.text(ax.x + ax.w / 2, ax.y + ax.h + 34, note + '   (frequency, log scale →)', 's m')
    return f.svg('Frequency responses of the four basic filters on a logarithmic frequency axis')


# ------------------------------------------------------------------ 3. RC circuits
def _rc_lp(f, ox, oy):
    yt, yb = oy, oy + 120
    f.text(ox + 120, oy - 40, 'RC low-pass', 'l b ty')
    f.node(ox, yt, 'V_i', 'left'); f.node(ox, yb, '', 'left')
    f.comp('R', ox, yt, ox + 120, yt, 'R', '', pos='top')
    f.wire((ox + 120, yt), (ox + 190, yt))
    f.comp('C', ox + 150, yt, ox + 150, yb, 'C', '', pos='right') if False else None
    f.wire((ox + 120, yt), (ox + 150, yt)); f.dot(ox + 150, yt, 3.5, 'fm')
    f.comp('C', ox + 150, yt, ox + 150, yb, 'C', '', pos='right')
    f.wire((ox, yb), (ox + 190, yb))
    f.wire((ox + 150, yt), (ox + 190, yt))
    f.node(ox + 190, yt, 'V_o', 'right'); f.node(ox + 190, yb, '', 'right')


def _rc_hp(f, ox, oy):
    yt, yb = oy, oy + 120
    f.text(ox + 120, oy - 40, 'RC high-pass', 'l b ty')
    f.node(ox, yt, 'V_i', 'left'); f.node(ox, yb, '', 'left')
    f.comp('C', ox, yt, ox + 120, yt, 'C', '', pos='top')
    f.wire((ox + 120, yt), (ox + 150, yt)); f.dot(ox + 150, yt, 3.5, 'fm')
    f.comp('R', ox + 150, yt, ox + 150, yb, 'R', '', pos='right')
    f.wire((ox, yb), (ox + 190, yb))
    f.wire((ox + 150, yt), (ox + 190, yt))
    f.node(ox + 190, yt, 'V_o', 'right'); f.node(ox + 190, yb, '', 'right')


def rc_circuits():
    f = Fig(900, 420)
    _rc_lp(f, 70, 80); _rc_hp(f, 520, 80)
    for ox, a, b, fa, fb in ((20, 'Very low f:  X_C = 1/(2πfC) → ∞  (open circuit)', 'V_o = V_i   (passes)', 'Very high f:  X_C → 0  (short circuit)', 'V_o = 0   (blocked)'),
                             (470, 'Very low f:  X_C → ∞  (open, no current)', 'V_o = 0   (blocked)', 'Very high f:  X_C → 0  (short circuit)', 'V_o = V_i   (passes)')):
        f.rect(ox, 245, 410, 140, 'bxg', 10)
        f.text(ox + 205, 275, a, 's')
        f.text(ox + 205, 298, b, 's b tg' if 'passes' in b else 's b tr')
        f.text(ox + 205, 330, fa, 's')
        f.text(ox + 205, 353, fb, 's b tg' if 'passes' in fb else 's b tr')
    return f.svg('RC low-pass and RC high-pass circuits with their behaviour at very low and very high frequency')


# ------------------------------------------------------------------ 4. RC responses (linear gain + phase)
def rc_resp():
    f = Fig(900, 560)
    xt = [(-2, '0.01 f_c'), (-1, '0.1 f_c'), (0, 'f_c'), (1, '10 f_c'), (2, '100 f_c')]
    for x0, title, mag, ph, pt, pl in ((70, 'Low-pass', _lp, lambda u: -math.degrees(math.atan(u)), [(-90, '−90°'), (-45, '−45°'), (0, '0°')], -45),
                                       (500, 'High-pass', _hp, lambda u: 90 - math.degrees(math.atan(u)), [(90, '90°'), (45, '45°'), (0, '0°')], 45)):
        a1 = Axes(f, x0, 50, 330, 170, -2, 2, 0, 1.1)
        _box(a1, xt, [(0, '0'), (0.5, '0.5'), (0.707, '0.707'), (1, '1')], '', '|V_o / V_i|')
        a1.hline(0.7071, 'sy dash'); a1.vline(0, 'sy dash', 0, 0.7071)
        a1.curve(lambda x: mag(10 ** x), 'sv', n=300)
        a1.dot(0, 0.7071, 'fy', 5)
        f.text(a1.x + a1.w / 2, 30, title, 'l b ty')
        a1.label(0, 0.7071, '−3 dB', 's b ty', 'start', 12, 22 if title == 'High-pass' else -10)
        a2 = Axes(f, x0, 300, 330, 170, -2, 2, -100, 100) if title == 'High-pass' else Axes(f, x0, 300, 330, 170, -2, 2, -100, 100)
        _box(a2, xt, [(-90, '−90°'), (-45, '−45°'), (0, '0°'), (45, '45°'), (90, '90°')], 'frequency (log scale)', 'phase')
        a2.curve(lambda x: ph(10 ** x), 'sg', n=300)
        a2.vline(0, 'sy dash')
        a2.dot(0, pl, 'fy', 5)
        a2.label(0, pl, ('−45°: V_o lags' if title == 'Low-pass' else '+45°: V_o leads'), 's b ty', 'start', 14, 18 if title == 'Low-pass' else -10)
    return f.svg('Magnitude and phase of the RC low-pass and high-pass filters against frequency')


# ------------------------------------------------------------------ 5. band-pass: cascade (Example 22.8)
def bp_cascade():
    f = Fig(900, 600)
    yt, yb = 70, 170
    f.text(450, 28, 'High-pass section (C₁, R₁)  then  low-pass section (R₂, C₂)', 'l b ty')
    f.node(40, yt, 'V_i', 'left'); f.node(40, yb, '', 'left')
    f.comp('C', 40, yt, 200, yt, 'C₁ = 1500 pF', '', pos='top')
    f.wire((200, yt), (250, yt)); f.dot(250, yt, 3.5, 'fm')
    f.comp('R', 250, yt, 250, yb, 'R₁ = 1 kΩ', '', pos='right')
    f.wire((250, yt), (330, yt))
    f.comp('R', 330, yt, 500, yt, 'R₂ = 40 kΩ', '', pos='top')
    f.wire((500, yt), (560, yt)); f.dot(560, yt, 3.5, 'fm')
    f.comp('C', 560, yt, 560, yb, 'C₂ = 4 pF', '', pos='right')
    f.wire((560, yt), (680, yt))
    f.wire((40, yb), (680, yb))
    f.node(680, yt, 'V_o', 'right'); f.node(680, yb, '', 'right')
    f.text(770, 112, 'f₁ = 1/(2πR₁C₁) = 106.1 kHz', 's b tv', 'middle')
    f.text(770, 138, 'f₂ = 1/(2πR₂C₂) = 994.7 kHz', 's b ti', 'middle')
    f.text(770, 166, '(first estimates only)', 's m', 'middle')
    ax = Axes(f, 80, 250, 700, 270, 3.5, 7, 0, 1.08)
    xt = [(4, '10 kHz'), (5, '100 kHz'), (6, '1 MHz'), (7, '10 MHz')]
    _box(ax, xt, [(0, '0'), (0.5, '0.5'), (0.636, '0.636'), (0.9, '0.90'), (1, '1')], 'frequency f (log scale)', '|V_o / V_i|')
    f1, f2 = 106103.3, 994718.4
    hp = lambda x: _hp(10 ** x / f1)
    lp = lambda x: _lp(10 ** x / f2)
    ax.curve(hp, 'sv dash', n=300); ax.curve(lp, 'si dash', n=300)
    # exact loaded response
    R1, C1, R2, C2 = 1e3, 1500e-12, 40e3, 4e-12
    def H(fr):
        s = 1j * 2 * math.pi * fr
        zc1, zc2 = 1 / (s * C1), 1 / (s * C2)
        zl = R2 + zc2
        zp = 1 / (1 / R1 + 1 / zl)
        return abs(zp / (zp + zc1) * zc2 / zl)
    ax.curve(lambda x: H(10 ** x), 'sy', n=400)
    ax.hline(0.636, 'sm dash')
    ax.vline(L10(88542), 'sy dash', 0, 0.636); ax.vline(L10(1192000), 'sy dash', 0, 0.636)
    f.text(ax.X(L10(88542)) - 6, ax.y + ax.h - 8, '88.5 kHz', 's b ty', 'end')
    f.text(ax.X(L10(1192000)) + 6, ax.y + ax.h - 8, '1.19 MHz', 's b ty', 'start')
    ax.label(L10(325000), 0.9, 'peak 0.90 at 325 kHz', 's b ty', 'middle', 0, 34)
    ax.label(3.62, 0.15, 'high-pass alone', 's b tv', 'start', 0, 0)
    ax.label(6.95, 0.9, 'low-pass alone', 's b ti', 'end', 0, 0)
    f.text(450, 575, 'Solid gold = the real circuit (the two sections load each other); dashed = each section on its own', 's m')
    return f.svg('Band-pass filter built from a high-pass section followed by a low-pass section, with the combined response')


# ------------------------------------------------------------------ 6. series RLC band-pass and band-stop
def rlc_filters():
    f = Fig(900, 600)
    f.text(225, 28, 'Band-pass: V_o across R', 'l b ty'); f.text(675, 28, 'Band-stop: V_o across L + C', 'l b ty')
    for ox, bp in ((40, True), (490, False)):
        yt, yb = 75, 185
        f.node(ox, yt, 'V_i', 'left'); f.node(ox, yb, '', 'left')
        if bp:
            f.comp('L', ox, yt, ox + 90, yt, 'L', '', pos='top')
            f.comp('C', ox + 90, yt, ox + 180, yt, 'C', '', pos='top')
            f.wire((ox + 180, yt), (ox + 230, yt)); f.dot(ox + 230, yt, 3.5, 'fm')
            f.comp('R', ox + 230, yt, ox + 230, yb, 'R', '', pos='right')
            f.wire((ox + 230, yt), (ox + 300, yt)); f.node(ox + 300, yt, 'V_o', 'right')
        else:
            f.comp('R', ox, yt, ox + 150, yt, 'R', '', pos='top')
            f.wire((ox + 150, yt), (ox + 230, yt)); f.dot(ox + 230, yt, 3.5, 'fm')
            f.comp('L', ox + 230, yt, ox + 230, yt + 55, 'L', '', pos='right')
            f.comp('C', ox + 230, yt + 55, ox + 230, yb, 'C', '', pos='right')
            f.wire((ox + 230, yt), (ox + 300, yt)); f.node(ox + 300, yt, 'V_o', 'right')
        f.wire((ox, yb), (ox + 300, yb)); f.node(ox + 300, yb, '', 'right')
    # band-stop output is across series L+C: redraw its labels
    f.text(490 + 300 + 6, 60 - 14, '', 's')
    q = 20
    for ox, fn, col in ((60, lambda u: _bp(u, q), 'sv'), (510, lambda u: _bs(u, q), 'si')):
        ax = Axes(f, ox, 240, 340, 220, 0.9, 1.1, 0, 1.1)
        xt = [(0.9, '0.9'), (0.95, '0.95'), (1.0, 'f₀'), (1.05, '1.05'), (1.1, '1.1')]
        _box(ax, xt, [(0, '0'), (0.707, '0.707'), (1, '1')], 'f / f₀', '|V_o / V_i|')
        ax.hline(0.7071, 'sy dash')
        f1 = (-1 / (2 * q) + math.sqrt(1 + 1 / (4 * q * q)))
        f2 = (1 / (2 * q) + math.sqrt(1 + 1 / (4 * q * q)))
        ax.vline(f1, 'sy dash', 0, 0.7071); ax.vline(f2, 'sy dash', 0, 0.7071)
        ax.curve(lambda x: fn(x), col, n=400)
        f.text(ax.X(f1) - 4, ax.y + ax.h - 10, 'f₁', 's b ty', 'end'); f.text(ax.X(f2) + 4, ax.y + ax.h - 10, 'f₂', 's b ty', 'start')
        f.dim = None
    f.rect(40, 520, 820, 62, 'bxg', 10)
    f.text(450, 546, 'Both:  f₀ = 1/(2π√(LC)),   BW = f₂ − f₁ = R/(2πL) = f₀/Q,   Q = ω₀L/R   (here Q = 20, so the notch is narrow)', 's b ty')
    f.text(450, 568, 'Example: R = 250 Ω, L = 1 mH, C = 40 pF → f₀ = 795.8 kHz, BW = 39.8 kHz, f₁ = 776.1 kHz, f₂ = 815.9 kHz', 's')
    return f.svg('Series RLC band-pass and band-stop filters with their responses for Q equal to 20')


# ------------------------------------------------------------------ Bode generic machinery
def _fac_mag(fac, w):
    k = fac[0]
    if k == 'K': return 20 * L10(fac[1])
    if k == 's': return fac[1] * 20 * L10(w)
    if k == 'z': return fac[2] * 10 * L10(1 + (w / fac[1]) ** 2)
    if k == 'p': return -fac[2] * 10 * L10(1 + (w / fac[1]) ** 2)


def _fac_ph(fac, w):
    k = fac[0]
    if k == 'K': return 0
    if k == 's': return fac[1] * 90
    if k == 'z': return fac[2] * math.degrees(math.atan(w / fac[1]))
    if k == 'p': return -fac[2] * math.degrees(math.atan(w / fac[1]))


def _asy_mag(fac, x):  # x = log10 w
    k = fac[0]
    if k == 'K': return 20 * L10(fac[1])
    if k == 's': return fac[1] * 20 * x
    c = L10(fac[1])
    s = 20 * fac[2] * max(0, x - c)
    return s if k == 'z' else -s


def _asy_ph(fac, x):
    k = fac[0]
    if k == 'K': return 0
    if k == 's': return fac[1] * 90
    c = L10(fac[1])
    t = min(1, max(0, (x - (c - 1)) / 2))
    v = 90 * fac[2] * t
    return v if k == 'z' else -v


def _bode_panel(f, x0, y0, w, hm, hp, facs, xlo, xhi, ylo, yhi, plo, phi, ytm, ytp, title, terms=True):
    am = Axes(f, x0, y0, w, hm, xlo, xhi, ylo, yhi)
    xt = [(e, f'{10 ** e:g}') for e in range(xlo, xhi + 1)]
    _box(am, xt, [(v, f'{v:g}') for v in ytm], '', 'dB')
    f.text(x0 + w / 2, y0 - 14, title, 's b ty')
    total_a = lambda x: sum(_asy_mag(fc, x) for fc in facs)
    total_t = lambda x: sum(_fac_mag(fc, 10 ** x) for fc in facs)
    if terms:
        for fc in facs:
            if fc[0] != 'K' or len(facs) == 1:
                _cc(am, lambda x, fc=fc: _asy_mag(fc, x), 'sm dash')
    _cc(am, total_t, 'sv')
    _cc(am, total_a, 'sy')
    ap = Axes(f, x0, y0 + hm + 50, w, hp, xlo, xhi, plo, phi)
    _box(ap, xt, [(v, f'{v:g}°') for v in ytp], 'ω  (rad/s, log scale)', 'phase')
    pt_a = lambda x: sum(_asy_ph(fc, x) for fc in facs)
    pt_t = lambda x: sum(_fac_ph(fc, 10 ** x) for fc in facs)
    if terms:
        for fc in facs:
            if fc[0] != 'K':
                _cc(ap, lambda x, fc=fc: _asy_ph(fc, x), 'sm dash')
    _cc(ap, pt_t, 'sg')
    _cc(ap, pt_a, 'sy')
    return am, ap


# ------------------------------------------------------------------ 7. the building blocks
def bode_blocks():
    f = Fig(900, 470)
    items = [('K', [('K', 10)], 'constant K = 10', '20 log K = 20 dB, flat, 0°'),
             ('jω', [('s', 1)], 'zero at origin  jω', '+20 dB/dec through 0 dB at ω = 1;  +90°'),
             ('1/jω', [('s', -1)], 'pole at origin  1/jω', '−20 dB/dec through 0 dB at ω = 1;  −90°'),
             ('1+jω/ωc', [('z', 10, 1)], 'simple zero  1 + jω/ωc', '0 dB until ωc, then +20 dB/dec;  0° → +90°'),
             ('1/(1+jω/ωc)', [('p', 10, 1)], 'simple pole  1/(1 + jω/ωc)', '0 dB until ωc, then −20 dB/dec;  0° → −90°')]
    w = 128
    for k, (nm, facs, title, note) in enumerate(items):
        x0 = 62 + k * 172
        am = Axes(f, x0, 60, w, 130, -1, 2, -40, 40)
        _box(am, [(-1, '0.1'), (0, '1'), (1, '10'), (2, '100')], [(-40, '−40'), (0, '0'), (40, '40')], '', '')
        _cc(am, lambda x, fc=facs: sum(_fac_mag(a, 10 ** x) for a in fc), 'sv')
        _cc(am, lambda x, fc=facs: sum(_asy_mag(a, x) for a in fc), 'sy')
        ap = Axes(f, x0, 240, w, 130, -1, 2, -100, 100)
        _box(ap, [(-1, '0.1'), (0, '1'), (1, '10'), (2, '100')], [(-90, '−90°'), (0, '0°'), (90, '90°')], 'ω (log)', '')
        _cc(ap, lambda x, fc=facs: sum(_fac_ph(a, 10 ** x) for a in fc), 'sg')
        _cc(ap, lambda x, fc=facs: sum(_asy_ph(a, x) for a in fc), 'sy')
        f.text(x0 + w / 2, 30, nm, 's b ty')
    names = ['dB: 20 log K', 'dB: +20 dB/decade', 'dB: −20 dB/decade', 'dB: break at ωc', 'dB: break at ωc']
    f.text(450, 425, 'Gold = straight-line (asymptotic) sketch,  orange / green = exact.   Corner frequency ωc = 10 in the last two.', 's m')
    f.text(450, 447, 'Real poles and zeros are the only building blocks you need: any transfer function is a product of these five.', 's b ty')
    return f.svg('The five building blocks of a Bode plot with their straight-line approximations')


# ------------------------------------------------------------------ 8. Sadiku Example 14.3
def bode_ex143():
    f = Fig(900, 560)
    facs = [('K', 10), ('s', 1), ('p', 2, 1), ('p', 10, 1)]
    _bode_panel(f, 70, 50, 740, 200, 170, facs, -1, 3, -40, 40, -110, 110, [-40, -20, 0, 20, 40], [-90, -45, 0, 45, 90], 'H(ω) = 200 jω / ((jω + 2)(jω + 10)) = 10·jω / ((1 + jω/2)(1 + jω/10))')
    return f.svg('Bode magnitude and phase plot for Sadiku Example 14.3 with the individual terms dashed')


def bode_ex144():
    f = Fig(900, 600)
    facs = [('K', 0.4), ('s', -1), ('z', 10, 1), ('p', 5, 2)]
    _bode_panel(f, 70, 50, 740, 220, 190, facs, -1, 3, -90, 20, -200, 40, [-80, -60, -40, -20, 0], [-180, -135, -90, -45, 0], 'H(ω) = (jω + 10) / (jω (jω + 5)²) = 0.4 (1 + jω/10) / (jω (1 + jω/5)²)')
    return f.svg('Bode magnitude and phase plot for Sadiku Example 14.4 with the individual terms dashed')


def bode_pp():
    f = Fig(900, 600)
    _bode_panel(f, 60, 60, 340, 170, 150, [('K', 1), ('s', -1), ('z', 2, 1), ('p', 10, 1)], -1, 3, -50, 30, -120, 20, [-40, -20, 0, 20], [-90, -45, 0], 'Practice 14.3:  5(jω+2) / (jω(jω+10))', terms=False)
    _bode_panel(f, 500, 60, 340, 170, 150, [('K', 0.125), ('s', 1), ('p', 4, 1), ('p', 10, 2)], -1, 3, -60, 30, -200, 100, [-40, -20, 0], [-180, -90, 0, 90], 'Practice 14.4:  50jω / ((jω+4)(jω+10)²)', terms=False)
    return f.svg('Bode plots for Sadiku practice problems 14.3 and 14.4')


FIGS = {
    'l7_db_scale': db_scale,
    'l7_filter_types': filter_types,
    'l7_rc_circuits': rc_circuits,
    'l7_rc_resp': rc_resp,
    'l7_bp_cascade': bp_cascade,
    'l7_rlc_filters': rlc_filters,
    'l7_bode_blocks': bode_blocks,
    'l7_bode_ex143': bode_ex143,
    'l7_bode_ex144': bode_ex144,
    'l7_bode_pp': bode_pp,
}
