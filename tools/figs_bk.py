"""Figures for the textbook practice problems (drawn from scratch; values read from the book's problem statements)."""
import math
from svglib import Fig, Axes, Phasors, text

PI = math.pi
FIGS = {}
def fig(fn):
    FIGS[fn.__name__] = fn
    return fn


def _panel(f, x, y, w, h, title, amp, phase_deg, freq, note):
    """one small sine panel: amp*sin(theta + phase) against theta in degrees"""
    f.text(x, y, title, 's b ts', 'start')
    f.text(x + w, y, freq, 's m', 'end')
    top = y + 12
    ax = Axes(f, x + 52, top, w - 60, h, -200, 380, -1.5, 1.5)
    ax.frame(grid_y=[-1, 1])
    ax.curve(lambda t: math.sin(math.radians(t + phase_deg)), 'sv', 200)
    ax.xticks([(-180, '−180°'), (180, '180°'), (360, '360°')], 15)
    ax.yticks([(1, amp), (-1, '−' + amp)], -8)
    f.text(x + w, top + h + 26, note, 's m', 'end')


@fig
def bk_l1_expr():
    f = Fig(780, 540)
    cells = [
        ('Problem 29(a)', '6', 30, 'f = 2 kHz', 'rises through zero at −30°'),
        ('Problem 29(b)', '20', -60, 'f = 60 Hz', 'rises through zero at +60°'),
        ('Problem 30', '120', -80, 'f = 1000 Hz', 'rises through zero at +80°'),
        ('Problem 31', '12', 135, 'f = 2 kHz', 'rises through zero at −135°'),
        ('Problem 32', '8', 30, 'f = 500 Hz', 'rises through zero at −30° (π/6)'),
    ]
    units = ['mV', 'mA', 'µV', 'mV', 'mV']
    for k, (t, amp, ph, fl, note) in enumerate(cells):
        col, row = k % 2, k // 2
        _panel(f, 15 + col * 390, 22 + row * 175, 370, 105, t, amp + ' ' + units[k], ph, fl, note)
    return f.svg('Five sine waves with different phase shifts: read amplitude, frequency and phase')


@fig
def bk_l1_p41():
    f = Fig(700, 280)
    ax = Axes(f, 70, 30, 560, 190, 0, 30, -4, 7.5)
    ax.frame(grid_x=[5, 10, 20, 30], grid_y=[-3, 3, 6], xlabel='t (ms)', ylabel='v (V)')
    ax.xticks([(5, '5'), (10, '10'), (20, '20'), (30, '30')], 16)
    ax.yticks([(6, '6'), (3, '3'), (-3, '−3')], -8)
    segs = [(0, 5, 0), (5, 10, 6), (10, 20, 3), (20, 30, -3)]
    for a, b, v in segs:
        if v: f.rect(ax.X(a), min(ax.Y(v), ax.Y(0)), ax.X(b) - ax.X(a), abs(ax.Y(v) - ax.Y(0)), 'fillv' if v > 0 else 'fillp', 0)
    pts = [(0, 0), (5, 0), (5, 6), (10, 6), (10, 3), (20, 3), (20, -3), (30, -3), (30, 0)]
    f.path('M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts), 'sv')
    f.text(ax.X(7.5), ax.Y(6) - 8, '6×5 = 30', 's b tv')
    f.text(ax.X(15), ax.Y(3) - 8, '3×10 = 30', 's b tv')
    f.text(ax.X(25), ax.Y(-3) + 18, '−3×10 = −30', 's b tp')
    f.text(350, 268, 'one period = 30 ms', 's m')
    return f.svg('Stepped waveform over 30 milliseconds with areas 30, 30 and minus 30')


@fig
def bk_l1_p55():
    f = Fig(700, 290)
    ax = Axes(f, 70, 30, 560, 190, 0, 12, -3.2, 9.5)
    ax.frame(grid_x=[4, 8, 10, 12], grid_y=[-2, 8], xlabel='t (s)', ylabel='v (V)')
    ax.xticks([(4, '4'), (8, '8'), (10, '10'), (12, '12')], 16)
    ax.yticks([(8, '8'), (-2, '−2')], -8)
    ax.fill(lambda t: 2 * t, 0, 4, 0, 'fillv')
    ax.fill(lambda t: 8, 4, 8, 0, 'fillv')
    ax.fill(lambda t: -2, 8, 10, 0, 'fillp')
    pts = [(0, 0), (4, 8), (8, 8), (8, -2), (10, -2), (10, 0), (12, 0)]
    f.path('M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts), 'sv')
    f.text(ax.X(2), ax.Y(8) + 4, 'ramp  v = 2t', 's b tv')
    f.text(ax.X(6), ax.Y(8) - 8, 'flat 8 V', 's b tv')
    f.text(ax.X(9), ax.Y(-2) + 18, '−2 V', 's b tp')
    f.text(350, 278, 'one period = 12 s', 's m')
    return f.svg('Ramp, flat top, a short negative step and a zero stretch over 12 seconds')


@fig
def bk_l1_p37():
    f = Fig(720, 300)
    ax = Axes(f, 60, 30, 570, 220, -90, 380, -190, 190)
    ax.frame(grid_x=[0, 120, 180, 270, 360], grid_y=[-160, 160], xlabel='ωt (deg)', ylabel='v (V)')
    ax.xticks([(-60, '−60°'), (180, '180°'), (360, '360°')], 16)
    ax.yticks([(160, '160'), (-160, '−160')], -8)
    ax.curve(lambda t: 160 * math.sin(math.radians(t + 60)), 'sv', 300)
    ax.dot(120, 0, 'fy'); ax.dot(30, 160, 'fp', 5)
    ax.label(120, 0, 't₁ : ωt = 120°', 's b ty', 'start', 10, -14)
    ax.label(30, 160, 'peak at ωt = 30°', 's b tp', 'start', 10, -8)
    ax.dot(-60, 0, 'fw')
    return f.svg('v = 160 sin(ωt + 60°): zero crossing at 120 degrees, peak at 30 degrees')


# ================================================================== Lecture 2 helpers
import cmath
COL = {'R': ('sg', 'fg', 'tg'), 'L': ('sr', 'fr', 'tr'), 'C': ('spu', 'fpu', 'tpu'),
       'E': ('sv', 'fv', 'tv'), 'I': ('si', 'fi', 'ti'), 'S': ('si', 'fi', 'ti')}


def _phasor_panel(f, x0, y0, w, h, chain, total, ref, ref_name, total_name, total_key='E', ref_key='I'):
    """chain: list of (name, complex, key) drawn tip-to-tail from the origin.
    total: complex drawn from the origin (the sum). ref: complex drawn dashed (reference quantity)."""
    pts = [0j]
    for _, z, _k in chain: pts.append(pts[-1] + z)
    allp = pts + [total]
    mx = max(abs(p) for p in allp) or 1
    refv = None
    if ref is not None:
        # scale the reference to about 45 % of the longest vector so it is visible but never dominant
        refv = ref / abs(ref) * mx * .45
        allp = allp + [refv]
    xs = [p.real for p in allp] + [0]; ys = [p.imag for p in allp] + [0]
    pad = 26
    k = min((w - 2 * pad) / ((max(xs) - min(xs)) or 1), (h - 2 * pad) / ((max(ys) - min(ys)) or 1))
    ox = x0 + pad - min(xs) * k; oy = y0 + h - pad + min(ys) * k
    P = Phasors(f, ox, oy, k)
    f.arrow(*P.P(min(xs) - .02 * mx, 0), *P.P(max(xs) + .06 * mx, 0), 'ax', 'fm', 8)
    f.arrow(*P.P(0, min(ys) - .02 * mx), *P.P(0, max(ys) + .06 * mx), 'ax', 'fm', 8)
    # chain
    cur = 0j
    for name, z, key in chain:
        a = P.P(cur.real, cur.imag); b = P.P((cur + z).real, (cur + z).imag)
        f.arrow(a[0], a[1], b[0], b[1], COL[key][0], COL[key][1], 10)
        mxp, myp = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        f.text(mxp + nx * 16 * (1 if ny < 0 else -1), myp + ny * 16 * (1 if ny < 0 else -1) + 4, name, 'l b ' + COL[key][2])
        cur += z
    # reference (dashed)
    if refv is not None:
        ex, ey = P.P(refv.real, refv.imag)
        f.arrow(ox, oy, ex, ey, COL[ref_key][0] + ' dash', COL[ref_key][1], 9)
        f.text(ex + (8 if refv.real >= 0 else -8), ey + (-6 if refv.imag >= 0 else 14), ref_name, 'l b ' + COL[ref_key][2], 'start' if refv.real >= 0 else 'end')
    # total
    tp = P.P(total.real, total.imag)
    f.arrow(ox, oy, tp[0], tp[1], COL[total_key][0], COL[total_key][1], 11)
    f.text(tp[0] / 2 + ox / 2 + (-14 if total.imag >= 0 else -14), tp[1] / 2 + oy / 2 + (-6 if total.imag >= 0 else 16), total_name, 'xl b ' + COL[total_key][2], 'end')


def _series_panel(f, x0, y0, elems, src_label, i_label):
    """elems: list of (kind, label) with kind in R, L, C drawn along the top of a loop."""
    n = len(elems)
    wid = 60 + n * 82 + 30
    ty, by = y0 + 66, y0 + 176
    xs = x0 + 40
    f.AC(xs, by, xs, ty, '', pos='left')
    f.text(xs - 20, by + 40, src_label, 's b tv', 'start')
    f.wire((xs, ty), (xs + 28, ty))
    x = xs + 28
    for kind, lab in elems:
        x2 = x + 82
        {'R': f.R, 'L': f.Lc, 'C': f.Cc}[kind](x, ty, x2, ty, lab, pos='top', **({'gap': 14} if kind == 'C' else {}))
        x = x2
    f.wire((x, ty), (x + 22, ty), (x + 22, by), (xs, by))
    f.arrow(xs + 10, ty - 36, xs + 52, ty - 36, 'si', 'fi', 9); f.text(xs + 31, ty - 44, i_label, 'l b ti')
    return x + 22


def _parallel_panel(f, x0, y0, branches, src_label, w_each=70):
    """branches: list of (kind, label); a source on the left and one branch per entry."""
    w_each = 118 if len(branches) >= 3 else 100
    ty, by = y0 + 30, y0 + 175
    xs = x0 + 40
    f.AC(xs, by, xs, ty, '', pos='left')
    f.text(xs - 20, by + 40, src_label, 's b tv', 'start')
    xe = xs + 40 + len(branches) * w_each
    f.wire((xs, ty), (xe, ty)); f.wire((xs, by), (xe, by))
    for k, (kind, lab) in enumerate(branches):
        x = xs + 40 + k * w_each
        f.wire((x, ty), (x, ty + 36)); f.wire((x, by - 36), (x, by))
        f.comp(kind, x, ty + 36, x, by - 36, lab, pos='right', **({'gap': 14} if kind == 'C' else {}))
        f.dot(x, ty); f.dot(x, by)
    return xe


def _mk_series(w, h, elems, src, ilab, chain, total, ref, tname='E'):
    f = Fig(w, h)
    xr = _series_panel(f, 0, 0, elems, src, ilab)
    _phasor_panel(f, 440, 10, w - 450, h - 20, chain, total, ref, 'I', tname, 'E', 'I')
    return f


@fig
def bk_l2_p15():
    E = cmath.rect(100, 0); Z = 8 + 6j; I = E / Z
    f = _mk_series(880, 270, [('R', 'R = 8 Ω'), ('L', 'X_L = 6 Ω')], 'E = 100∠0° V', 'I',
                   [('V_R', I * 8, 'R'), ('V_L', I * 6j, 'L')], E, I)
    f.text(220, 245, 'Series circuit, book problem 15', 's m')
    f.text(660, 262, 'Phasors: V_R ∥ I, V_L 90° ahead, and E closes the triangle', 's m')
    return f.svg('Series RL circuit with its phasor diagram: VR in phase with I, VL 90 degrees ahead, E is the sum')


@fig
def bk_l2_p16():
    w = 2 * PI * 60; XC = 1 / (w * 91e-6); E = cmath.rect(120, 20); Z = 18 - 1j * XC; I = E / Z
    f = _mk_series(880, 270, [('R', 'R = 18 Ω'), ('C', 'C = 91 µF')], 'E = 120∠20° V', 'I',
                   [('V_R', I * 18, 'R'), ('V_C', I * (-1j * XC), 'C')], E, I)
    f.text(220, 245, 'Series circuit, book problem 16 (f = 60 Hz)', 's m')
    f.text(660, 262, 'V_C lags I by 90°, so the current leads E', 's m')
    return f.svg('Series RC circuit with its phasor diagram: the current leads the source voltage')


@fig
def bk_l2_p17():
    E = cmath.rect(70.7 / 2 ** .5, 0); Z = 4 + 6j - 10j; I = E / Z
    f = _mk_series(880, 290, [('R', '4 Ω'), ('L', 'X_L = 6 Ω'), ('C', 'X_C = 10 Ω')], 'e = 70.7 sin 377t', 'I',
                   [('V_R', I * 4, 'R'), ('V_L', I * 6j, 'L'), ('V_C', I * -10j, 'C')], E, I)
    f.text(240, 262, 'Series circuit, book problem 17', 's m')
    f.text(660, 282, 'Capacitive: V_C is longer than V_L', 's m')
    return f.svg('Series RLC circuit with its phasor diagram: capacitive because VC exceeds VL')


@fig
def bk_l2_p29():
    E = cmath.rect(20, 40); XL, XC = 20, 1 / (1000 * 39e-6); Z = 30 + 1j * (XL - XC); I = E / Z
    f = _mk_series(880, 290, [('R', 'R = 30 Ω'), ('L', 'L = 20 mH'), ('C', 'C = 39 µF')], 'e = √2·20 sin(1000t+40°)', 'I',
                   [('V_R', I * 30, 'R'), ('V_L', I * 1j * XL, 'L'), ('V_C', I * -1j * XC, 'C')], E, I)
    f.text(240, 262, 'Series circuit, book problem 29 (ω = 1000 rad/s)', 's m')
    f.text(660, 282, 'V_C slightly longer than V_L: weakly capacitive', 's m')
    return f.svg('Series RLC circuit with its phasor diagram: slightly capacitive')


def _mk_parallel(w, h, branches, src, chain, total, ref, ref_name='V', tname='I'):
    f = Fig(w, h)
    _parallel_panel(f, 0, 0, branches, src)
    _phasor_panel(f, 440, 10, w - 450, h - 20, chain, total, ref, ref_name, tname, 'I', 'E')
    return f


@fig
def bk_l2_p9():
    Is = 2 + 0j; Y = 0.1 - 0.05j; E = Is / Y
    f = _mk_parallel(880, 260, [('R', 'R = 10 Ω'), ('L', 'X_L = 20 Ω')], 'I_s = 2∠0° A',
                     [('I_R', E / 10, 'R'), ('I_L', E / 20j, 'L')], Is, E, 'E', 'I_s')
    f.text(160, 252, 'Parallel circuit, book problem 9', 's m')
    return f.svg('Parallel RL circuit with its phasor diagram: IR in phase with E, IL lagging by 90 degrees')


@fig
def bk_l2_p12():
    Is = cmath.rect(3 / 2 ** .5, 60); Y = 1 / 1.2 - 1j / 2 + 1j / 5; E = Is / Y
    f = _mk_parallel(880, 280, [('R', 'R = 1.2 Ω'), ('L', 'X_L = 2 Ω'), ('C', 'X_C = 5 Ω')], 'I_s = 3 sin(377t+60°)',
                     [('I_R', E / 1.2, 'R'), ('I_L', E / 2j, 'L'), ('I_C', E / -5j, 'C')], Is, E, 'E', 'I_s')
    f.text(200, 270, 'Parallel circuit, book problem 12', 's m')
    return f.svg('Parallel RLC circuit with its phasor diagram: net inductive')


# ================================================================== Lecture 3
@fig
def bk_l3_p5():
    f = Fig(800, 300)
    ty, by = 70, 230
    f.AC(70, by, 70, ty, '', pos='left'); f.text(70, by + 44, 'E₁ = 10∠0° V', 's b tv')
    f.wire((70, ty), (110, ty)); f.R(110, ty, 230, ty, 'R = 4 Ω', pos='top'); f.dot(230, ty)
    f.Cc(230, ty, 350, ty, 'X_C = 8 Ω', pos='top', gap=14); f.wire((350, ty), (430, ty))
    f.AC(430, by, 430, ty, '', pos='left'); f.text(430, by + 44, 'E₂ = 40∠60° V', 's b tv')
    f.wire((230, ty), (230, ty + 30)); f.Lc(230, ty + 30, 230, by - 30, 'X_L = 6 Ω', pos='right'); f.wire((230, by - 30), (230, by)); f.dot(230, by)
    f.wire((70, by), (430, by)); f.gnd(230, by)
    f.loop(150, 150, 34, 'I₁', cw=True, cls='ti'); f.loop(330, 150, 34, 'I₂', cw=True, cls='tp')
    f.text(540, 120, 'Two meshes, both clockwise.', 's m', 'start'); f.text(540, 140, 'The coil is shared, so the', 's m', 'start'); f.text(540, 160, 'cross terms carry j6.', 's m', 'start')
    return f.svg('Two-mesh network with a shared coil: mesh currents I1 and I2')


@fig
def bk_l3_p19():
    f = Fig(760, 300)
    ty, by = 70, 230
    # branch 1: 5 ohm + source
    f.wire((90, ty), (90, ty + 10)); f.R(90, ty + 10, 90, ty + 80, '5 Ω', pos='left')
    f.AC(90, by, 90, ty + 100, '', pos='left'); f.wire((90, ty + 80), (90, ty + 100))
    f.text(60, by + 44, 'E = 30∠50° V', 's b tv', 'start')
    f.wire((90, ty), (210, ty)); f.dot(210, ty)
    f.wire((210, ty), (210, ty + 30)); f.Lc(210, ty + 30, 210, by - 30, 'L = 0.1 mH', pos='right'); f.wire((210, by - 30), (210, by)); f.dot(210, by)
    f.Cc(210, ty, 380, ty, 'C = 4.7 µF', pos='top', gap=14); f.dot(380, ty)
    f.wire((380, ty), (380, ty + 40)); f.R(380, ty + 40, 380, by - 40, '2 Ω', pos='right'); f.wire((380, by - 40), (380, by)); f.dot(380, by)
    f.wire((380, ty), (520, ty)); f.wire((520, ty), (520, ty + 30)); f.Is(520, by - 30, 520, ty + 30, '', pos='right'); f.wire((520, by - 30), (520, by))
    f.text(535, 155, 'I = 4∠90° A', 's b ti', 'start')
    f.wire((90, by), (520, by)); f.gnd(300, by)
    f.text(210, ty - 22, 'V₁', 'l b ty'); f.text(380, ty - 22, 'V₂', 'l b ty')
    f.text(350, 285, 'f = 10 kHz:   X_L = 6.283 Ω,   X_C = 3.386 Ω', 's m')
    return f.svg('Two-node network with a source branch, a coil, a capacitor between the nodes, a resistor and a current source')


# ================================================================== Lecture 4
@fig
def bk_l4_p2():
    f = Fig(880, 290)
    ty, by = 70, 230
    f.wire((90, ty), (380, ty))
    f.Is(90, by, 90, ty, '', pos='left'); f.text(30, by + 44, 'I = 0.3∠60° A', 's b ti', 'start')
    f.wire((90, by), (380, by)); f.dot(90, ty); f.dot(90, by)
    f.wire((230, ty), (230, ty + 30)); f.Lc(230, ty + 30, 230, by - 30, 'X_L = 10 Ω', pos='right'); f.wire((230, by - 30), (230, by)); f.dot(230, ty); f.dot(230, by)
    f.wire((380, ty), (380, ty + 8)); f.Cc(380, ty + 8, 380, ty + 80, 'X_C = 5 Ω', pos='right', gap=14)
    f.wire((380, ty + 80), (380, ty + 98)); f.AC(380, by, 380, ty + 98, '', pos='right'); f.text(380, by + 44, 'E = 15∠0° V', 's b tv')
    f.arrow(352, ty + 20, 352, ty + 66, 'si', 'fi', 9); f.text(344, ty + 48, 'I_C', 'l b ti', 'end')
    f.gnd(160, by)
    f.text(500, 90, 'E acting alone (I open):', 'l b tv', 'start'); f.text(500, 112, 'I_C′ = 3∠90° A', 'l b', 'start')
    f.text(500, 150, 'I acting alone (E shorted):', 'l b ti', 'start'); f.text(500, 172, 'I_C″ = 0.6∠60° A', 'l b', 'start')
    f.line(500, 192, 800, 192, 'gr')
    f.text(500, 218, 'Add the PHASORS:', 'l b', 'start'); f.text(500, 242, 'I_C = 0.3 + j3.52 = 3.532∠85.13° A', 'l b ty', 'start')
    return f.svg('Superposition: one source acts at a time and the two capacitor currents add as phasors')


@fig
def bk_l4_p16():
    f = Fig(960, 290)
    ty, by = 70, 230
    f.AC(70, by, 70, ty, '', pos='left'); f.text(70, by + 44, 'E = 25∠30° V', 's b tv')
    f.wire((70, ty), (110, ty)); f.R(110, ty, 230, ty, 'R = 2 kΩ', pos='top'); f.dot(230, ty)
    f.Lc(230, ty, 350, ty, 'X_L = 6 kΩ', pos='top'); f.terminal(380, ty, 'a', 'top'); f.wire((350, ty), (376, ty))
    f.wire((230, ty), (230, ty + 40)); f.Cc(230, ty + 40, 230, by - 40, 'X_C = 3 kΩ', pos='right', gap=14); f.wire((230, by - 40), (230, by)); f.dot(230, by)
    f.wire((70, by), (376, by)); f.terminal(380, by, 'b', 'bottom'); f.gnd(160, by)
    f.line(380, ty + 12, 380, by - 12, 'sm dash'); f.text(395, 155, 'R_L removed', 's m', 'start')
    f.text(580, 90, 'Z(Th): short the source, then look in at a–b', 'l b', 'start'); f.text(580, 112, 'Z(Th) = jX_L + R ∥ (−jX_C)', 's m', 'start')
    f.text(580, 150, 'E(Th): open a–b, so no current flows in X_L', 'l b', 'start'); f.text(580, 172, 'E(Th) = voltage across X_C', 's m', 'start')
    f.text(580, 194, '    = E · (−jX_C) / (R − jX_C)', 's m', 'start')
    return f.svg('Thevenin problem: source, R, XL and XC with the load removed at terminals a and b')


@fig
def bk_l4_p48():
    f = Fig(800, 280)
    ty, by = 70, 230
    f.AC(70, by, 70, ty, '', pos='left'); f.text(70, by + 44, 'E = 120∠0° V', 's b tv')
    f.wire((70, ty), (100, ty)); f.R(100, ty, 200, ty, 'R = 3 Ω', pos='top'); f.Lc(200, ty, 300, ty, 'X_L = 4 Ω', pos='top'); f.dot(300, ty)
    f.wire((300, ty), (300, ty + 40)); f.Cc(300, ty + 40, 300, by - 40, 'X_C = 6 Ω', pos='right', gap=14); f.wire((300, by - 40), (300, by)); f.dot(300, by)
    f.wire((300, ty), (460, ty)); f.wire((300, by), (460, by)); f.wire((70, by), (300, by))
    f.wire((460, ty), (460, ty + 40)); f.box(430, ty + 40, 60, by - ty - 80, 'Z_L', 'bx', 'l b ty'); f.wire((460, by - 40), (460, by))
    f.terminal(460, ty, '', 'top'); f.terminal(460, by, '', 'bottom')
    f.text(560, 130, 'Everything left of Z_L is', 's m', 'start'); f.text(560, 150, 'the "source" the load sees', 's m', 'start')
    return f.svg('Maximum power transfer: a source with series R and XL and a shunt capacitor feeding a load ZL')


# ================================================================== Lecture 5
@fig
def bk_l5_p14():
    f = Fig(880, 470)
    ty, by = 70, 185
    f.AC(60, by, 60, ty, '', pos='left'); f.text(60, by + 40, 'V_g = 120∠0° V', 's b tv')
    f.wire((60, ty), (90, ty)); f.R(90, ty, 180, ty, 'R_p = 4 Ω', pos='top'); f.Lc(180, ty, 270, ty, 'X_p = 12 Ω', pos='top')
    f.wire((270, ty), (300, ty)); f.wire((60, by), (300, by))
    f.transformer(300, 350, ty, by)
    f.text(325, by + 40, 'ideal 4 : 1', 's b ty')
    f.wire((350, ty), (400, ty)); f.Lc(400, ty, 490, ty, 'X_s = 2 Ω', pos='top'); f.R(490, ty, 580, ty, 'R_s = 1 Ω', pos='top'); f.wire((580, ty), (640, ty))
    f.wire((640, ty), (640, ty + 30)); f.R(640, ty + 30, 640, by - 30, 'R_L = 12 Ω', pos='right'); f.wire((640, by - 30), (640, by)); f.wire((350, by), (640, by))
    f.text(410, 28, 'The real circuit (book figure 23.61)', 'l b')
    # reflected
    ty2, by2 = 330, 445
    f.line(20, 245, 800, 245, 'gr')
    f.text(410, 275, 'Everything moved to the primary side (multiply secondary impedances by a² = 16)', 'l b')
    f.AC(60, by2, 60, ty2, '', pos='left'); f.text(60, by2 + 0, '', 's')
    f.wire((60, ty2), (90, ty2)); f.R(90, ty2, 200, ty2, 'R_e = 20 Ω', pos='top'); f.Lc(200, ty2, 330, ty2, 'X_e = 44 Ω', pos='top'); f.wire((330, ty2), (430, ty2))
    f.wire((430, ty2), (430, ty2 + 30)); f.R(430, ty2 + 30, 430, by2 - 30, 'a²R_L = 192 Ω', pos='right'); f.wire((430, by2 - 30), (430, by2)); f.wire((60, by2), (430, by2))
    f.text(590, 340, 'R_e = R_p + a²R_s = 4 + 16·1 = 20 Ω', 's m', 'start'); f.text(590, 362, 'X_e = X_p + a²X_s = 12 + 16·2 = 44 Ω', 's m', 'start')
    f.text(590, 396, 'Z(total) = 20 + 192 + j44', 'l b ty', 'start'); f.text(590, 418, '= 212 + j44 = 216.5∠11.7° Ω', 'l b ty', 'start')
    return f.svg('Transformer with winding resistances and reactances, then the same circuit reflected to the primary side')


# ================================================================== Lecture 6
@fig
def bk_l6_rlc():
    f = Fig(940, 300)
    # left: current in the series RLC circuit of problems 23 and 24 (R = 200 ohm, L = 0.1 H, 200 V step)
    f.text(60, 24, 'Problems 23 and 24: i(t) after a 200 V step', 's b ts', 'start')
    ax = Axes(f, 60, 50, 360, 180, 0, 8, -0.05, 1.05)
    ax.frame(grid_x=[2, 4, 6, 8], grid_y=[.5, 1], xlabel='t (ms)', ylabel='i (A)')
    ax.xticks([(2, '2'), (4, '4'), (6, '6'), (8, '8')], 16)
    ax.yticks([(.5, '0.5'), (1, '1')], -8)
    s1, s2 = -51.3167, -1948.683
    ax.curve(lambda t: 1.05409 * (math.exp(s1 * t / 1000) - math.exp(s2 * t / 1000)), 'si', 300)
    ax.curve(lambda t: 2000 * (t / 1000) * math.exp(-1000 * t / 1000), 'sv', 300)
    ax.dot(1.9168, 0.9302, 'fi'); ax.dot(1.0, 0.7358, 'fv')
    ax.label(2.2, 0.9302, 'C = 100 µF: overdamped, peak 0.93 A at 1.92 ms', 's b ti', 'start', 8, -10)
    ax.label(2.5, 0.52, 'C = 10 µF: critical, peak 0.74 A at 1 ms', 's b tv', 'start', 0, 0)
    # right: R-voltage of the underdamped circuit of problem 26
    f.text(500, 24, 'Problem 26: v_R(t) after a 10 V step', 's b ts', 'start')
    bx = Axes(f, 500, 50, 380, 180, 0, 140, -4, 4)
    bx.frame(grid_x=[40, 80, 120], grid_y=[3, -3], xlabel='t (ms)', ylabel='v_R (V)')
    bx.xticks([(40, '40'), (80, '80'), (120, '120')], 16)
    bx.yticks([(3, '3'), (-3, '−3')], -8)
    A, al, wd = 3.5921, 25.0, 139.194
    bx.curve(lambda t: A * math.exp(-al * t / 1000) * math.sin(wd * t / 1000), 'sg', 400)
    bx.curve(lambda t: A * math.exp(-al * t / 1000), 'sm dash', 100)
    bx.curve(lambda t: -A * math.exp(-al * t / 1000), 'sm dash', 100)
    bx.label(62, 3.0, 'envelope 3.59·e^(−25t)', 's m', 'start', 0, 0)
    bx.label(62, 2.3, 'rings at 139 rad/s', 's b tg', 'start', 0, 0)
    f.text(470, 284, 'Overdamped and critical curves never go negative; the underdamped one rings.', 's m')
    return f.svg('Series RLC step responses: overdamped and critical current curves, and an underdamped ringing resistor voltage')


@fig
def bk_l6_z25():
    f = Fig(860, 320)
    ax = Axes(f, 90, 40, 700, 220, -1, 1, 0, 3000)
    ax.frame(grid_x=[-1, -.602, 0, .602, 1], grid_y=[1000, 2000, 3000], xlabel='f / f₀', ylabel='|Z| (Ω)')
    ax.xticks([(-1, '0.1'), (-.602, '0.25'), (-.301, '0.5'), (0, '1'), (.301, '2'), (.602, '4'), (1, '10')], 18)
    ax.yticks([(1000, '1000'), (2000, '2000'), (3000, '3000')], -8)
    zs = lambda n: 2000 * math.sqrt(1 + 0.01 * (n - 1 / n) ** 2)
    zp = lambda n: 2000 / math.sqrt(1 + 100 * (n - 1 / n) ** 2)
    ax.curve(lambda u: zs(10 ** u), 'sr', 300)
    ax.curve(lambda u: zp(10 ** u), 'si', 300)
    for n in (.25, .5, 1, 2, 4):
        ax.dot(math.log10(n), zp(n), 'fi', 4.5)
        ax.dot(math.log10(n), zs(n), 'fr', 4.5)
    ax.label(0, 2600, 'series: Q = 0.1, almost flat at 2 kΩ', 's b tr', 'middle', 0, 0)
    ax.label(.1, 1300, 'parallel: Q = 10, sharp peak', 's b ti', 'start', 10, 0)
    ax.label(-.602, 53, '53 Ω', 's ti', 'middle', 0, -12)
    ax.label(-.301, 133, '133 Ω', 's ti', 'middle', 0, -12)
    ax.label(0, 1750, '2000 Ω', 's ti', 'start', 12, 0)
    f.text(430, 306, 'Same R = 2 kΩ, L = 40 mH, C = 1 µF; f₀ = 795.8 Hz', 's m')
    return f.svg('Impedance magnitude against frequency for the same R, L and C connected in series and in parallel')


# ================================================================== Lecture 7
def _logx(ax, lo, hi, labels):
    ax.xticks([(math.log10(v), s) for v, s in labels], 18)


@fig
def bk_l7_hp23():
    f = Fig(940, 290)
    f.text(60, 24, 'Problem 23(a): gain A = Vo/Vi', 's b ts', 'start')
    ax = Axes(f, 60, 50, 370, 170, -1.3, 1.3, 0, 1.15)
    ax.frame(grid_x=[-1, -.301, 0, .301, 1], grid_y=[.5, 1], xlabel='f / fc', ylabel='A')
    ax.xticks([(-1, '0.1'), (-.301, '0.5'), (0, '1'), (.301, '2'), (1, '10')], 18)
    ax.yticks([(.5, '0.5'), (1, '1')], -8)
    A = lambda n: 1 / math.sqrt(1 + 1 / n ** 2)
    ax.curve(lambda u: A(10 ** u), 'sv', 200)
    for n, t, dy, dx in [(.1, '0.0995', -12, 12), (.5, '0.447', -8, -26), (1, '0.707', 6, -34), (2, '0.894', 20, 18), (10, '0.995', 20, 0)]:
        ax.dot(math.log10(n), A(n), 'fv'); ax.label(math.log10(n), A(n), t, 's b tv', 'middle', dx, dy)
    f.text(520, 24, 'Problem 23(b): phase θ (Vo leads Vi)', 's b ts', 'start')
    bx = Axes(f, 520, 50, 370, 170, -1.3, 1.3, 0, 100)
    bx.frame(grid_x=[-1, -.301, 0, .301, 1], grid_y=[45, 90], xlabel='f / fc', ylabel='θ')
    bx.xticks([(-1, '0.1'), (-.301, '0.5'), (0, '1'), (.301, '2'), (1, '10')], 18)
    bx.yticks([(45, '45°'), (90, '90°')], -8)
    th = lambda n: math.degrees(math.atan(1 / n))
    bx.curve(lambda u: th(10 ** u), 'si', 200)
    for n, t, dy, dx in [(.1, '84.3°', -12, 22), (.5, '63.4°', -12, 24), (1, '45°', -12, 22), (2, '26.6°', -12, 24), (10, '5.7°', -12, 0)]:
        bx.dot(math.log10(n), th(n), 'fi'); bx.label(math.log10(n), th(n), t, 's b ti', 'middle', dx, dy)
    f.text(470, 272, 'High-pass: the output leads, by 45° exactly at the corner frequency', 's m')
    return f.svg('High-pass filter gain and phase against frequency with the five requested points marked')


@fig
def bk_l7_bp29():
    f = Fig(900, 480)
    ty, by = 60, 150
    f.AC(50, by, 50, ty, '', pos='left'); f.text(50, by + 36, 'Vi = 1∠0° V', 's b tv')
    f.wire((50, ty), (80, ty)); f.R(80, ty, 190, ty, 'R_l = 12 Ω', pos='top'); f.Lc(190, ty, 300, ty, 'L = 4.7 mH', pos='top'); f.Cc(300, ty, 410, ty, 'C = 560 pF', pos='top', gap=12)
    f.wire((410, ty), (470, ty)); f.wire((470, ty), (470, ty + 30)); f.R(470, ty + 30, 470, by - 30, 'R = 160 Ω', pos='right'); f.wire((470, by - 30), (470, by))
    f.wire((50, by), (470, by)); f.terminal(470, ty, '', 'top'); f.terminal(470, by, '', 'bottom'); f.text(500, 76, 'Vo across R', 'l b tv', 'start')
    f.text(620, 70, 'Series resonant, so the gain peaks at fs', 's m', 'start'); f.text(620, 90, 'and falls on both sides.', 's m', 'start')
    ax = Axes(f, 90, 215, 700, 200, 80, 120, 0, 1.1)
    ax.frame(grid_x=[85, 90, 95, 100, 105, 110, 115], grid_y=[.5, 1], xlabel='f (kHz)', ylabel='Vo/Vi')
    ax.xticks([(85, '85'), (90, '90'), (95, '95'), (100, '100'), (105, '105'), (110, '110'), (115, '115')], 18)
    ax.yticks([(.5, '0.5'), (1, '1')], -8)
    R, Rl, L, C = 160, 12, 4.7e-3, 560e-12
    def H(u):
        w = 2 * PI * u * 1e3
        return abs(R / (R + Rl + 1j * (w * L - 1 / (w * C))))
    ax.curve(H, 'sv', 400)
    fs = 1 / (2 * PI * math.sqrt(L * C)); pk = R / (R + Rl)
    ax.vline(fs / 1e3, 'sm dash'); ax.dot(fs / 1e3, pk, 'fv')
    ax.label(fs / 1e3, pk, 'fs = 98.1 kHz, 0.930', 's b tv', 'start', 12, -2)
    ax.hline(pk / math.sqrt(2), 'sm dash')
    f1, f2 = 95.233, 101.057
    ax.vline(f1, 'sm dash', 0, pk / math.sqrt(2)); ax.vline(f2, 'sm dash', 0, pk / math.sqrt(2))
    ax.dim(f1, 0.2, f2, 0.2, '', 0, 0); ax.label((f1 + f2) / 2, 0.2, 'bandwidth ≈ 5.8 kHz', 's b tv', 'middle', 0, -8)
    ax.label(f1, 0, '95.2', 's b tv', 'middle', -4, 30); ax.label(f2, 0, '101.1', 's b tv', 'middle', 4, 30)
    ax.label(80.5, pk / math.sqrt(2), '0.707 × peak = 0.658', 's m', 'start', 0, -6)
    f.text(94, 462, 'Gain is 0.707 × peak at the two cutoff frequencies (kHz values in orange).', 's m', 'start')
    return f.svg('Series RLC band-pass filter circuit and its gain curve with the resonant peak marked')


def _sup(n):
    return ''.join({'-': '⁻', '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}[c] for c in str(n))


def _bframe(f, ax, xgrid, ygrid, ylab, ytick_lab, xlab=None):
    """plain boxed frame: grid, ticks on the left and (optionally) the bottom, no arrows through the data"""
    for g in xgrid: f.line(ax.X(g), ax.y, ax.X(g), ax.y + ax.h, 'gr')
    for g in ygrid: f.line(ax.x, ax.Y(g), ax.x + ax.w, ax.Y(g), 'gr')
    f.rect(ax.x, ax.y, ax.w, ax.h, 'ax fn', 0)
    for v, t in ytick_lab: f.text(ax.x - 8, ax.Y(v) + 4, t, 's m', 'end')
    f.text(ax.x - 8, ax.y - 8, ylab, 's m', 'end')
    if xlab:
        for g in xgrid: f.text(ax.X(g), ax.y + ax.h + 18, '10' + _sup(g), 's m')
        f.text(ax.x + ax.w, ax.y + ax.h + 34, xlab, 's m', 'end')


def _bode(f, x, y, w, hm, hp, H, asym, wlo, whi, mlim, plim, mticks, pticks):
    lo, hi = math.log10(wlo), math.log10(whi)
    decades = list(range(int(lo), int(hi) + 1))
    ax = Axes(f, x, y, w, hm, lo, hi, mlim[0], mlim[1])
    _bframe(f, ax, decades, [v for v, _ in mticks], 'dB', mticks)
    ax.curve(lambda u: asym(10 ** u), 'sm dash', 300)
    ax.curve(lambda u: 20 * math.log10(abs(H(1j * 10 ** u))), 'sv', 300)
    bx = Axes(f, x, y + hm + 34, w, hp, lo, hi, plim[0], plim[1])
    _bframe(f, bx, decades, [v for v, _ in pticks], 'degrees', pticks, 'ω (rad/s)')
    bx.curve(lambda u: math.degrees(cmath.phase(H(1j * 10 ** u))), 'si', 300)
    return ax, bx


@fig
def bk_l7_bode15():
    f = Fig(900, 480)
    H = lambda s: 2 * (s + 1) / ((s + 2) * (s + 10))
    def asym(w):
        return 20 * math.log10(0.1) + 20 * math.log10(max(1, w / 1)) - 20 * math.log10(max(1, w / 2)) - 20 * math.log10(max(1, w / 10))
    f.text(450, 16, 'H(s) = 2(s + 1) / [(s + 2)(s + 10)],  s = jω.   Solid = exact, dashed = straight-line (Bode) approximation', 's b ts')
    ax, bx = _bode(f, 90, 50, 740, 190, 130, lambda s: H(s), asym, 0.1, 100, (-40, -5), (-100, 40),
                   [(-14, '−14'), (-20, '−20'), (-30, '−30')], [(0, '0°'), (-45, '−45°'), (-90, '−90°')])
    ax.label(-.95, -20, '−20 dB: DC gain 0.1', 's b ts', 'start', 0, -8)
    ax.label(.15, -17.4, '+20 dB/dec', 's b ts', 'end', -4, 0)
    ax.label(.65, -12.2, 'flat', 's b ts', 'middle', 0, 0)
    ax.label(1.35, -19.5, '−20 dB/dec', 's b ts', 'start', 8, 0)
    for v, t in [(0, 'ω = 1'), (math.log10(2), 'ω = 2'), (1, 'ω = 10')]:
        ax.vline(v, 'sm dash thin'); ax.label(v, -38, t, 's ts', 'start', 5, 0)
    return f.svg('Bode magnitude and phase plot of a transfer function with one zero and two poles')


@fig
def bk_l7_bode19():
    f = Fig(900, 480)
    H = lambda s: 80 * s / ((s + 10) * (s + 20) * (s + 40))
    def asym(w):
        return 20 * math.log10(0.01 * w) - sum(20 * math.log10(max(1, w / c)) for c in (10, 20, 40))
    f.text(450, 16, 'H(s) = 80s / [(s + 10)(s + 20)(s + 40)],  s = jω.   Solid = exact, dashed = straight-line approximation', 's b ts')
    ax, bx = _bode(f, 90, 50, 740, 190, 130, lambda s: H(s), asym, 1, 1000, (-90, -5), (-200, 100),
                   [(-20, '−20'), (-40, '−40'), (-60, '−60'), (-80, '−80')], [(90, '90°'), (0, '0°'), (-90, '−90°'), (-180, '−180°')])
    ax.label(.5, -52, '+20 dB/dec', 's b ts', 'end', 0, 0)
    ax.label(1.15, -15.5, 'flat', 's b ts', 'middle', 0, 0)
    ax.label(1.5, -42, '−20 dB/dec', 's b ts', 'start', 0, 0)
    ax.label(2.25, -52, '−40 dB/dec', 's b ts', 'start', 0, 0)
    for v, t in [(1, 'ω = 10'), (math.log10(20), '20'), (math.log10(40), '40')]:
        ax.vline(v, 'sm dash thin'); ax.label(v, -86, t, 's ts', 'start', 5, 0)
    return f.svg('Bode magnitude and phase plot of a band-pass transfer function with three poles and one zero at the origin')


# ================================================================== Lecture 8
@fig
def bk_l8_p4():
    f = Fig(940, 330)
    ys = {'A': 60, 'B': 130, 'C': 200}
    f.line(50, 60, 50, 252, 'w')
    for k, y in ys.items():
        f.AC(50, y, 120, y, '', pos='top'); f.text(85, y - 26, f'E({k}N)', 's b tv')
        f.wire((120, y), (230, y)); f.terminal(120, y, '', 'top')
        f.text(206, y - 10, k, 'l b')
        f.arrow(150, y - 12, 200, y - 12, 'si', 'fi', 7)
        f.R(230, y, 340, y, '20 Ω', pos='top'); f.wire((340, y), (390, y))
    f.line(390, 60, 390, 252, 'w'); f.dot(50, 252); f.dot(390, 252)
    f.wire((50, 252), (390, 252)); f.text(220, 276, 'neutral wire N–n: carries I(N) = 0 when the load is balanced', 's m')
    f.text(50, 44, 'N', 'l b'); f.text(390, 44, 'n', 'l b')
    f.text(200, 24, 'Y source → Y load, four wires', 's b ts')
    # star of currents
    P = Phasors(f, 560, 175, 22)
    P.axes((-5, 5.5), (-5, 5.5), False)
    f.text(560, 24, 'Currents (6 A each)', 's b ts')
    for deg in (0, -120, 120):
        P.polar(5.2, deg, '', cls='si', fcls='fi', tcls='ti')
    f.text(P.P(5.2, 0)[0] + 6, P.P(5.2, 0)[1] - 10, 'I_a = 6∠0°', 's b ti', 'start')
    f.text(P.P(-2.6, -4.5)[0] - 6, P.P(-2.6, -4.5)[1] + 14, 'I_b = 6∠−120°', 's b ti', 'end')
    f.text(P.P(-2.6, 4.5)[0] - 6, P.P(-2.6, 4.5)[1] - 8, 'I_c = 6∠120°', 's b ti', 'end')
    # tip-to-tail triangle
    f.text(790, 24, 'Tip to tail they close', 's b ts')
    Q = Phasors(f, 745, 90, 30)
    cur = (0, 0)
    for deg in (0, -120, 120):
        t = math.radians(deg); vx, vy = 3.9 * math.cos(t), 3.9 * math.sin(t)
        Q.vec(vx, vy, '', cls='si', fcls='fi', start=cur); cur = (cur[0] + vx, cur[1] + vy)
    f.text(Q.P(1.95, 0)[0], Q.P(1.95, 0)[1] - 10, 'I_a', 's b ti')
    f.text(Q.P(2.93, -1.69)[0] + 12, Q.P(2.93, -1.69)[1] + 4, 'I_b', 's b ti', 'start')
    f.text(Q.P(.98, -1.69)[0] - 12, Q.P(.98, -1.69)[1] + 4, 'I_c', 's b ti', 'end')
    f.text(790, 250, 'sum = 0, so I(N) = 0', 's b ts')
    return f.svg('Four-wire Y-Y system with three 20 ohm loads and the phasor diagram of the three equal line currents')


@fig
def bk_l8_p14():
    f = Fig(940, 340)
    a, b, c = (230, 70), (360, 230), (100, 230)
    f.wire((230, 30), a); f.text(250, 36, 'A', 'l b'); f.arrow(230, 38, 230, 60, 'si', 'fi', 7); f.text(262, 58, 'I(Aa)', 's b ti', 'start')
    f.wire((420, 250), b); f.text(432, 246, 'B', 'l b'); f.arrow(405, 250, 378, 237, 'si', 'fi', 7); f.text(430, 276, 'I(Bb)', 's b ti', 'start')
    f.wire((40, 250), c); f.text(30, 246, 'C', 'l b', 'end'); f.arrow(55, 250, 83, 237, 'si', 'fi', 7); f.text(60, 276, 'I(Cc)', 's b ti', 'start')
    f.R(a[0], a[1], b[0], b[1], '22 Ω', pos='right'); f.R(b[0], b[1], c[0], c[1], '22 Ω', pos='bottom'); f.R(c[0], c[1], a[0], a[1], '22 Ω', pos='left')
    f.dot(*a); f.dot(*b); f.dot(*c)
    f.text(a[0], a[1] + 28, 'a', 'l b'); f.text(b[0] - 18, b[1] - 12, 'b', 'l b'); f.text(c[0] + 18, c[1] - 12, 'c', 'l b')
    f.text(230, 305, 'Δ load fed from a Y source: line voltage 208 V', 's m')
    P = Phasors(f, 650, 175, 14)
    P.axes((-8, 11), (-12, 10), False)
    f.text(650, 24, 'Phase currents (9.45 A) and line current', 's b ts')
    P.polar(9.4545, 0, '', cls='si', fcls='fi'); f.text(P.P(4.7, 0)[0], P.P(4.7, 0)[1] - 10, 'I(ab)', 's b ti')
    P.polar(9.4545, 120, '', cls='si', fcls='fi'); f.text(P.P(-4.7, 8.2)[0] - 6, P.P(-4.7, 8.2)[1] - 4, 'I(ca)', 's b ti', 'end')
    P.vec(4.7273, -8.1883, '', cls='sm dash', fcls='fm', start=(9.4545, 0), dashed=True)
    f.text(P.P(11.8, -4.0)[0] + 4, P.P(11.8, -4.0)[1], '−I(ca)', 's ts', 'start')
    P.polar(16.375, -30, '', cls='sv', fcls='fv'); f.text(P.P(8.2, -7.6)[0] - 8, P.P(8.2, -7.6)[1] + 4, 'I(Aa) = 16.38∠−30°', 's b tv', 'end')
    P.angle(5, -30, 0, '30°', 'sm', 's m', ldx=16, ldy=6)
    f.text(650, 322, 'I(Aa) = I(ab) − I(ca): √3 times bigger, and 30° behind I(ab)', 's m')
    return f.svg('Delta-connected 22 ohm load with the phasor diagram showing the line current is root three times the phase current and lags it by thirty degrees')


@fig
def bk_l8_p28():
    f = Fig(940, 320)
    f.text(220, 24, 'Voltages across the three 20 Ω branches', 's b ts')
    P = Phasors(f, 110, 90, 1.25)
    P.vec(100, 0, '', cls='sv', fcls='fv')
    P.vec(-50, -86.6, '', cls='sv', fcls='fv', start=(100, 0))
    P.vec(-50, 86.6, '', cls='sv', fcls='fv', start=(50, -86.6))
    f.text(P.P(50, 0)[0], P.P(50, 0)[1] - 10, 'V(ab) = 100∠0°', 's b tv')
    f.text(P.P(75, -43.3)[0] + 12, P.P(75, -43.3)[1] + 4, 'V(bc) = 100∠−120°', 's b tv', 'start')
    f.text(P.P(25, -43.3)[0] - 12, P.P(25, -43.3)[1] + 4, 'V(ca) = 100∠120°', 's b tv', 'end')
    f.text(220, 262, 'Tip to tail the three loop voltages close: sum = 0', 's m')
    f.text(700, 24, 'Phase currents (5 A) and line current', 's b ts')
    Q = Phasors(f, 580, 120, 18)
    Q.axes((-2, 12), (-7, 7), False)
    Q.polar(5, 0, '', cls='si', fcls='fi'); f.text(Q.P(2.5, 0)[0], Q.P(2.5, 0)[1] - 10, 'I(ab) = 5∠0°', 's b ti')
    Q.polar(5, 120, '', cls='si', fcls='fi'); f.text(Q.P(-2.5, 4.33)[0] - 6, Q.P(-2.5, 4.33)[1] - 4, 'I(ca) = 5∠120°', 's b ti', 'end')
    Q.vec(2.5, -4.33, '', cls='sm dash', fcls='fm', start=(5, 0), dashed=True)
    f.text(Q.P(7.7, -2.2)[0] + 4, Q.P(7.7, -2.2)[1], '−I(ca)', 's ts', 'start')
    Q.polar(8.66, -30, '', cls='sv', fcls='fv'); f.text(Q.P(7.5, -4.33)[0] + 8, Q.P(7.5, -4.33)[1] + 18, 'I(Aa) = 8.66∠−30°', 's b tv', 'start')
    f.text(700, 262, 'line current = √3 × phase current, 30° behind', 's m')
    return f.svg('Delta-delta system: closed triangle of the three branch voltages, and phase and line current phasors')


@fig
def bk_l8_p44():
    f = Fig(940, 300)
    ty, by = 90, 230
    f.AC(60, by, 60, ty, '', pos='left'); f.text(60, by + 40, 'E(AN) = 9238∠0° V', 's b tv')
    f.wire((60, ty), (90, ty)); f.R(90, ty, 190, ty, '4 Ω', pos='top'); f.Lc(190, ty, 290, ty, 'j20 Ω', pos='top')
    f.wire((290, ty), (420, ty)); f.arrow(310, ty - 14, 360, ty - 14, 'si', 'fi', 7); f.text(335, ty - 22, 'I(Aa)', 's b ti')
    f.wire((420, ty), (420, ty + 30)); f.Z(420, ty + 30, 420, by - 30, 'Z(load)', pos='right'); f.wire((420, by - 30), (420, by)); f.wire((60, by), (420, by))
    f.text(396, ty + 66, 'V(an)', 's b tv', 'end')
    f.text(580, 54, 'One phase tells the whole story', 's b ts', 'start')
    f.text(580, 76, '(balanced, so N and n are at the same potential)', 's m', 'start')
    f.text(580, 110, 'I(Aa) = 80 A, lagging the source by 54.84°', 's m', 'start')
    f.text(580, 134, 'Line loss  3·80²·4 = 76.8 kW', 's m', 'start')
    f.text(580, 158, 'Load 1200 kW  →  source 1276.8 kW', 's m', 'start')
    f.text(580, 182, 'Source pf = 1276.8 / (√3·16 kV·80 A) = 0.576', 's m', 'start')
    f.text(580, 206, 'V(an) = E(AN) − I(Aa)(4 + j20) = 7773∠−4.87° V', 's m', 'start')
    f.text(580, 230, 'Z(load) = V(an) / I(Aa) = 62.5 + j74.4 Ω', 's b tv', 'start')
    f.text(580, 262, 'Efficiency = 1200 / 1276.8 = 94.0 %', 's b ts', 'start')
    return f.svg('Single-phase equivalent of a balanced Y-Y system with line impedance 4 plus j20 ohms')
