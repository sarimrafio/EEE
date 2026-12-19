"""Figures for the extra worked problems taken from the handwritten lecture notes."""
import math
from svglib import Fig, Axes, Phasors, text

PI = math.pi
FIGS = {}
def fig(fn):
    FIGS[fn.__name__] = fn
    return fn


def shifted(dx):
    """Move a finished figure right by dx (room for a left-hand source label)."""
    import re
    def deco(fn):
        def wrapped():
            svg = fn()
            m = re.search(r'viewBox="0 0 (\d+(?:\.\d+)?) (\d+(?:\.\d+)?)"', svg)
            w, h = float(m.group(1)), m.group(2)
            svg = svg.replace(m.group(0), f'viewBox="0 0 {w + dx:g} {h}"', 1)
            k = svg.index('>', svg.index('<svg')) + 1
            svg = svg[:k] + f'<g transform="translate({dx},0)">' + svg[k:]
            return svg[:svg.rindex('</svg>')] + '</g></svg>'
        wrapped.__name__ = fn.__name__
        return wrapped
    return deco


# ============================================================ Lecture 1
@fig
def x_l1_wave():
    f = Fig(700, 300)
    ax = Axes(f, 70, 30, 560, 220, 0, 1.08, -7, 12)
    def v(t):
        if t < 0.25: return 40 * t
        if 0.5 <= t < 0.75: return -20 * (t - 0.5)
        return 0.0
    ax.frame(grid_x=[0.25, 0.5, 0.75, 1.0], grid_y=[-5, 5, 10], xlabel='', ylabel='v (V)')
    ax.xticks([(0.25, 'T/4'), (0.5, 'T/2'), (0.75, '3T/4'), (1.0, 'T')], 18)
    ax.yticks([(10, '10'), (5, '5'), (0, '0'), (-5, '−5')], -8)
    ax.fill(lambda t: v(t) if t < 0.25 else 0, 0, 0.25, 0, 'fillv')
    ax.fill(lambda t: v(t) if 0.5 <= t < 0.75 else 0, 0.5, 0.75, 0, 'fillp')
    pts = [(0, 0), (0.25, 10), (0.25, 0), (0.5, 0), (0.75, -5), (0.75, 0), (1.0, 0)]
    f.path('M' + ' L'.join(f'{ax.X(a):.1f} {ax.Y(b):.1f}' for a, b in pts), 'sv')
    f.text(ax.X(0.07), ax.Y(8.6), 'area +1.25 T', 's b tv')
    f.text(ax.X(0.62), ax.Y(-6.2), 'area −0.625 T', 's b tp')
    f.text(350, 285, 'net area = +0.625 T   →   V_{avg} = 0.625 V', 'l b ty')
    return f.svg('A waveform made of one positive and one negative triangle')


@fig
def x_l1_phasorsum():
    f = Fig(520, 300)
    P_ = Phasors(f, 90, 250, 16)
    f.arrow(*P_.P(-0.5, 0), *P_.P(14, 0), 'ax', 'fm', 8)
    f.text(*P_.P(14, -1.2), 'Re', 's m')
    a = (5, 0)
    b = (10 * math.cos(PI / 3), 10 * math.sin(PI / 3))
    s = (a[0] + b[0], a[1] + b[1])
    P_.vec(5, 0, 'I_1 = 5', 'sv', 'fv', 'tv', ldx=-6, ldy=22, anchor='middle')
    P_.vec(b[0], b[1], 'I_2 = 10∠60°', 'si', 'fi', 'ti', ldx=-8, ldy=-6, anchor='end')
    P_.vec(b[0], b[1], '', 'si thin dash', 'fi', 'ti', start=(5, 0))
    P_.vec(s[0], s[1], 'I_1 + I_2 = 13.23∠40.9°', 'sp', 'fp', 'tp', ldx=10, ldy=-6)
    P_.angle(3.5, 0, 40.9, '40.9°', 'sy thin', 's b ty', ldx=14, ldy=-2)
    return f.svg('Phasor addition of 5 and 10 at 60 degrees')


# ============================================================ Lecture 2
def _src_ac(f, x, y1, y2, label, pos='left'):
    f.comp('AC', x, y2, x, y1, label, '', pos=pos)


@fig
@shifted(55)
def x_l2_ex1():
    f = Fig(720, 220)
    ty, by = 60, 170
    x0 = 50
    f.comp('AC', x0, by, x0, ty, 'V', '100∠0° V', pos='left')
    f.wire((x0, ty), (90, ty))
    xs = [(90, 190, 'R', '4 Ω', '4 Ω'), (190, 290, 'L', 'j3 Ω', 'j3 Ω'), (290, 390, 'R', '6 Ω', '6 Ω'),
          (390, 490, 'C', '−j8 Ω', '−j8 Ω'), (490, 590, 'R', '2 Ω', '2 Ω')]
    for (a, b, k, lab, val) in xs:
        f.comp(k, a, ty, b, ty, lab, '', pos='top')
    f.wire((590, ty), (650, ty), (650, by), (x0, by))
    f.cur(110, ty - 36, 160, ty - 36, 'I', (0, -10))
    for (a, b, lab, col) in [(90, 290, 'V₁ (4 + j3)', 'tv'), (290, 490, 'V₂ (6 − j8)', 'tg'), (490, 590, 'V₃ (2)', 'tp')]:
        y = ty + 62
        cls = {'tv': 'sv', 'tg': 'sg', 'tp': 'sp'}[col]
        f.arrow(a, y, b, y, cls, {'tv': 'fv', 'tg': 'fg', 'tp': 'fp'}[col], 8)
        f.arrow(b, y, a, y, cls, {'tv': 'fv', 'tg': 'fg', 'tp': 'fp'}[col], 8)
        f.text((a + b) / 2, y + 18, lab, 's b ' + col)
    return f.svg('Series circuit of six impedance elements')


@fig
def x_l2_ex2():
    f = Fig(720, 250)
    ty, by = 70, 190
    f.comp('AC', 90, by, 90, ty, 'V = ?', '', pos='left')
    f.wire((90, ty), (100, ty))
    f.circle(128, ty, 18, 'bx'); f.text(128, ty + 5, 'A', 'l b'); f.text(128, ty - 28, '35 A', 's b ti')
    f.wire((146, ty), (190, ty))
    f.comp('R', 190, ty, 290, ty, 'R', '', pos='top')
    f.comp('L', 290, ty, 390, ty, 'r + L', '', pos='top')
    f.comp('C', 390, ty, 500, ty, 'C = 50 µF', '', pos='top', gap=14)
    f.wire((500, ty), (600, ty), (600, by), (90, by))
    for (a, b, lab, y, col) in [(190, 290, 'V₁ = 25 V (R)', ty + 54, 'tv'), (290, 390, 'V₂ = 40 V (coil)', ty + 54, 'tg'),
                                (190, 390, 'V₃ = 50 V (R + coil)', ty + 92, 'tp'), (390, 500, 'V₄ = 45 V (C)', ty + 54, 'tpu')]:
        cls = {'tv': 'sv', 'tg': 'sg', 'tp': 'sp', 'tpu': 'spu'}[col]
        fcl = {'tv': 'fv', 'tg': 'fg', 'tp': 'fp', 'tpu': 'fpu'}[col]
        f.arrow(a + 4, y, b - 4, y, cls, fcl, 7); f.arrow(b - 4, y, a + 4, y, cls, fcl, 7)
        f.text((a + b) / 2, y + 17, lab, 's b ' + col)
    return f.svg('Series R, coil and capacitor with four voltmeters and an ammeter')


@fig
def x_l2_ex2ph():
    f = Fig(560, 360)
    P_ = Phasors(f, 60, 290, 6)
    f.arrow(*P_.P(-1, 0), *P_.P(60, 0), 'ax', 'fm', 8)
    f.text(*P_.P(60, -3), 'Re (current I is the reference)', 's m', 'end')
    P_.vec(25, 0, 'V₁ = 25 (R)', 'sv', 'fv', 'tv', ldx=-75, ldy=-12, anchor='middle')
    P_.vec(5.5, 0, 'V_r = 5.5', 'sg', 'fg', 'tg', start=(25, 0), ldx=34, ldy=-12, anchor='middle')
    P_.vec(0, 39.62, 'V_L = 39.6', 'sg', 'fg', 'tg', start=(30.5, 0), ldx=10, ldy=4)
    P_.vec(0, -45, 'V_C = 45', 'spu', 'fpu', 'tpu', start=(30.5, 39.62), ldx=10, ldy=-70, anchor='start')
    P_.vec(30.5, -5.38, 'V = 31 V', 'sp', 'fp', 'tp', ldx=8, ldy=24)
    P_.vec(30.5, 39.62, 'V₂ = 40 (coil)', 'si thin', 'fi', 'ti', ldx=-8, ldy=-8, anchor='end')
    P_.angle(14, 0, 52.41, '52.4°', 'sy thin', 's b ty', ldx=8, ldy=-4)
    f.text(30, 24, 'Phasor diagram, drawn from the five voltmeter readings', 's m', 'start')
    return f.svg('Phasor diagram of the series R, coil and capacitor circuit')


@fig
@shifted(55)
def x_l2_rlc():
    f = Fig(640, 230)
    ty, by = 60, 170
    f.comp('AC', 50, by, 50, ty, 'v', '100 sin 40t', pos='left')
    f.wire((50, ty), (110, ty))
    f.comp('R', 110, ty, 230, ty, 'R', '10 Ω', pos='top')
    f.comp('L', 230, ty, 350, ty, 'L', '0.2 H → j8 Ω', pos='top')
    f.comp('C', 350, ty, 480, ty, 'C', '0.0014 F', pos='top', gap=14)
    f.wire((480, ty), (560, ty), (560, by), (50, by))
    f.cur(130, ty + 40, 200, ty + 40, 'i', (0, 16))
    return f.svg('Series RLC circuit driven by a sine source')


@fig
@shifted(55)
def x_l2_ex4():
    f = Fig(600, 280)
    ty, by = 50, 230
    f.comp('AC', 60, by, 60, ty, 'V', '100∠0° V', pos='left')
    f.wire((60, ty), (200, ty), (200, ty), (460, ty))
    f.wire((60, by), (460, by))
    for x, lab, val, cur in [(200, 'Z₁', '6 + j8 Ω', 'I₁ = 10∠−53.13° A'), (380, 'Z₂', '4 − j3 Ω', 'I₂ = 20∠36.87° A')]:
        f.dot(x, ty); f.dot(x, by)
        f.wire((x, ty), (x, ty + 45)); f.comp('Z', x, ty + 45, x, by - 45, lab, val, pos='right'); f.wire((x, by - 45), (x, by))
        f.text(x, by + 20, cur, 's b ti')
    f.cur(100, ty - 12, 150, ty - 12, 'I', (0, -8))
    return f.svg('Two parallel branches across a source')


@fig
@shifted(55)
def x_l2_ex5():
    f = Fig(680, 280)
    ty, by = 60, 220
    f.comp('AC', 50, by, 50, ty, 'V', '100∠0° V', pos='left')
    f.wire((50, ty), (100, ty))
    f.comp('Z', 100, ty, 240, ty, 'Z_{ef}', '1.6 + j7.2 Ω', pos='top')
    f.wire((240, ty), (330, ty)); f.wire((330, ty), (560, ty)); f.wire((50, by), (560, by))
    f.node(240, ty, 'e', 'top'); f.node(330, ty, 'f', 'top')
    f.text(560, ty - 8, 'g', 'l b', 'start')
    f.dot(330, ty); f.dot(330, by)
    for x, lab, val, nm in [(330, 'Z_{ab}', '6 − j8 Ω', 'ab'), (470, 'Z_{cd}', '4 + j3 Ω', 'cd')]:
        if x == 470: f.dot(470, ty); f.dot(470, by)
        f.wire((x, ty), (x, ty + 40)); f.comp('Z', x, ty + 40, x, by - 40, lab, val, pos='right'); f.wire((x, by - 40), (x, by))
    f.wire((560, ty), (560, by))
    return f.svg('A series impedance feeding two parallel branches')


@fig
@shifted(55)
def x_l2_ex6():
    f = Fig(760, 330)
    ty, by = 70, 270
    f.comp('AC', 50, by, 50, ty, 'E', '120 V, 60 Hz', pos='left')
    f.wire((50, ty), (100, ty))
    f.comp('L', 100, ty, 220, ty, 'L₁', 'j40 Ω', pos='top')
    f.wire((220, ty), (250, ty))
    f.dot(250, ty); f.dot(250, by)
    f.wire((250, by), (50, by))
    # branch 2 : R2 + C2
    f.wire((250, ty), (250, ty + 40))
    f.comp('R', 250, ty + 40, 250, ty + 120, 'R₂', '100 Ω', pos='right')
    f.comp('C', 250, ty + 120, 250, ty + 170, 'C₂', '−j70 Ω', pos='right', gap=12)
    f.wire((250, ty + 170), (250, by))
    # branch 3
    f.wire((250, ty), (680, ty), (680, ty + 20))
    f.wire((250, by), (680, by))
    f.dot(250, ty)
    f.wire((680, ty + 20), (680, ty + 40))
    items = [('R', 'R₃', '30 Ω'), ('R', 'R_L', '50 Ω'), ('C', 'C_L', '−j25 Ω'), ('L', 'L₄', 'j60 Ω'), ('R', 'R₄', '100 Ω')]
    ys = [ty + 20, ty + 70, ty + 120, ty + 170, ty + 220]
    f.wire((680, ty), (680, ty + 16))
    cur = ty + 16
    segs = [('R', 'R₃ 30 Ω'), ('R', 'R_L 50 Ω'), ('C', 'C_L −j25 Ω'), ('L', 'L₄ j60 Ω'), ('R', 'R₄ 100 Ω')]
    lens = [44, 44, 30, 44, 44]
    # simple vertical chain
    f.add('')
    y = ty + 14
    for (k, lab), ln in zip(segs, lens):
        f.comp(k, 680, y, 680, y + ln + 18, lab.split(' ')[0], ' '.join(lab.split(' ')[1:]), pos='right', gap=12)
        y += ln + 18
    f.wire((680, y), (680, by))
    f.text(150, ty - 22, 'I', 'l b ti')
    f.text(250 - 8, ty - 12, 'a', 's m', 'end')
    f.text(500, by + 28, 'load = R_L + C_L : Z_L = 50 − j25 Ω', 's m')
    return f.svg('Source with a series inductor feeding two parallel branches')
