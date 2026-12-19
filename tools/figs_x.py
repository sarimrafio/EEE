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


# ============================================================ helpers for the later lectures
def _vs(f, x, top, bot, label, val, kind='AC', pos='left'):
    f.comp(kind, x, bot, x, top, label, val, pos=pos)

def _vz(f, kind, x, top, bot, label, val, pos='right', **k):
    f.comp(kind, x, top, x, bot, label, val, pos=pos, **k)

def _hz(f, kind, x1, x2, y, label, val, pos='top', **k):
    f.comp(kind, x1, y, x2, y, label, val, pos=pos, **k)


# ============================================================ Lecture 3
@fig
@shifted(55)
def x_l3_conv():
    f = Fig(640, 200)
    ty, by = 50, 150
    _vs(f, 60, ty, by, 'E', '100∠0° V')
    f.wire((60, ty), (90, ty)); _hz(f, 'Z', 90, 210, ty, 'Z', '3 + j4 Ω'); f.wire((210, ty), (250, ty))
    f.wire((60, by), (250, by)); f.terminal(250, ty, 'a', 'top'); f.terminal(250, by, 'b', 'bottom')
    f.text(300, 105, '⇄', 'xl b ty')
    f.terminal(350, ty, 'a', 'top'); f.terminal(350, by, 'b', 'bottom')
    f.wire((350, ty), (500, ty)); f.wire((350, by), (500, by))
    f.dot(430, ty); f.dot(430, by); f.dot(500, ty); f.dot(500, by)
    f.wire((430, ty), (430, 70)); f.comp('I', 430, by - 5, 430, ty + 5, 'I', '20∠−53.13° A', pos='left')
    f.wire((500, ty), (500, 70)); f.comp('Z', 500, 70, 500, 130, 'Z', '3 + j4 Ω', pos='right'); f.wire((500, 130), (500, by))
    return f.svg('Source conversion: voltage source with series impedance and the equivalent current source with parallel impedance')


@fig
@shifted(50)
def x_l3_mesh():
    f = Fig(560, 270)
    ty, by = 60, 210
    _vs(f, 60, ty, by, 'E₁', '2∠0° V')
    f.wire((60, ty), (90, ty)); _hz(f, 'Z', 90, 200, ty, 'Z₁', 'j2 Ω'); f.wire((200, ty), (250, ty))
    f.dot(250, ty); f.dot(250, by)
    _vz(f, 'R', 250, ty, by, 'Z₂', '4 Ω')
    f.wire((250, ty), (290, ty)); _hz(f, 'C', 290, 400, ty, 'Z₃', '−j1 Ω', gap=14); f.wire((400, ty), (440, ty))
    f.wire((440, ty), (440, by - 30)); _vs(f, 440, by - 30 - 0, by - 30 - 0, '', '') if False else None
    f.wire((440, ty), (440, 100)); _vs(f, 440, 100, 170, 'E₂', '6∠0° V', pos='right'); f.wire((440, 170), (440, by))
    f.wire((60, by), (440, by))
    f.loop(155, 135, 30, 'I₁', True); f.loop(345, 135, 30, 'I₂', True)
    return f.svg('Two-mesh circuit with clockwise mesh currents')


@fig
@shifted(40)
def x_l3_nodal13():
    f = Fig(640, 270)
    ty, by = 70, 220
    _vs(f, 60, ty, by, 'E', '12∠0° V')
    f.wire((60, ty), (90, ty)); _hz(f, 'R', 90, 200, ty, 'R₁', '0.5 kΩ'); f.wire((200, ty), (260, ty))
    f.dot(260, ty); _vz(f, 'L', 260, ty, by, 'X_L', '10 kΩ'); f.dot(260, by)
    f.wire((260, ty), (300, ty)); _hz(f, 'R', 300, 410, ty, 'R₂', '2 kΩ'); f.wire((410, ty), (470, ty))
    f.dot(470, ty); _vz(f, 'C', 470, ty, by, 'X_C', '5 kΩ', gap=14); f.dot(470, by)
    f.wire((470, ty), (560, ty)); f.wire((560, ty), (560, 110)); f.comp('I', 560, 110, 560, 180, 'I', '4 mA', pos='right'); f.wire((560, 180), (560, by))
    f.wire((60, by), (560, by))
    f.text(260, ty - 22, 'V₁', 'l b tv'); f.text(470, ty - 22, 'V₂', 'l b tv')
    f.gnd(260, by + 2) if False else None
    return f.svg('Two-node circuit with inductor and capacitor shunts')


@fig
@shifted(50)
def x_l3_depnodal():
    f = Fig(640, 280)
    ty, by = 70, 230
    _vs(f, 60, ty, by, 'e', '20 cos 4t')
    f.wire((60, ty), (90, ty)); _hz(f, 'R', 90, 190, ty, '', '10 Ω'); f.wire((190, ty), (240, ty))
    f.dot(240, ty); _vz(f, 'C', 240, ty, by, '', '−j2.5 Ω', gap=14); f.dot(240, by)
    f.cur(212, 125, 212, 170, 'i_x', (-16, 4))
    f.wire((240, ty), (290, ty)); _hz(f, 'L', 290, 400, ty, '', 'j4 Ω'); f.wire((400, ty), (450, ty))
    f.dot(450, ty); _vz(f, 'L', 450, ty, by, '', 'j2 Ω'); f.dot(450, by)
    f.wire((450, ty), (540, ty), (540, 110)); f.comp('ID', 540, 110, 540, 185, '2i_x', '', pos='right'); f.wire((540, 185), (540, by))
    f.wire((60, by), (540, by))
    f.text(240, ty - 22, 'V₁', 'l b tv'); f.text(450, ty - 22, 'V₂', 'l b tv')
    return f.svg('Circuit with a dependent current source controlled by the capacitor current')


@fig
@shifted(40)
def x_l3_supernode():
    f = Fig(640, 300)
    ny, by = 120, 255
    f.add('<rect x="100" y="14" width="400" height="122" rx="16" class="sy dash" fill="none"/>')
    f.wire((150, ny), (150, 62)); f.comp('AC', 150, 62, 450, 62, '10∠45° V', '', pos='top'); f.wire((450, 62), (450, ny))
    f.comp('R', 150, ny, 450, ny, '4 Ω', '', pos='bottom')
    f.dot(150, ny); f.dot(450, ny)
    f.wire((150, ny), (150, 150)); _vz(f, 'C', 150, 150, 220, '', '−j3 Ω', gap=14); f.wire((150, 220), (150, by))
    f.wire((150, ny), (80, ny), (80, 150)); f.comp('I', 80, 220, 80, 150, '3∠0° A', '', pos='left'); f.wire((80, 220), (80, by))
    f.wire((450, ny), (450, 150)); _vz(f, 'L', 450, 150, 220, '', 'j6 Ω'); f.wire((450, 220), (450, by))
    f.wire((450, ny), (530, ny), (530, 150)); _vz(f, 'R', 530, 150, 220, '', '12 Ω'); f.wire((530, 220), (530, by))
    f.wire((80, by), (530, by)); f.dot(150, by); f.dot(450, by)
    f.text(135, ny + 26, 'V₁', 'l b tv', 'end'); f.text(465, ny + 26, 'V₂', 'l b tv', 'start')
    f.text(300, 175, 'supernode (dashed)', 's b ty')
    return f.svg('Two nodes joined by a voltage source form a supernode')


@fig
def x_l3_bridge():
    f = Fig(760, 300)
    # delta panel
    f.text(150, 28, 'Δ as given', 'l b ty')
    P, Q, R_ = (150, 60), (60, 220), (240, 220)
    f.wire((P[0], P[1]), (P[0], P[1]))
    f.comp('Z', P[0], P[1], Q[0], Q[1], 'Z_C', '3 + j4', pos='left')
    f.comp('C', P[0], P[1], R_[0], R_[1], 'Z_B', '−j4', pos='right', gap=14)
    f.comp('C', Q[0], Q[1], R_[0], R_[1], 'Z_A', '−j4', pos='top', gap=14)
    for pt, nm, pp in ((P, 'P', 'top'), (Q, 'Q', 'left'), (R_, 'R', 'right')):
        f.dot(*pt); f.text(pt[0] + (0 if pp == 'top' else (-14 if pp == 'left' else 14)), pt[1] + (-10 if pp == 'top' else 4), nm, 'l b')
    f.text(360, 150, '→', 'xl b ty')
    # star panel
    f.text(560, 28, 'Y after transformation', 'l b ty')
    N = (520, 140)
    f.dot(*N)
    f.comp('Z', 520, 140, 440, 70, 'Z₁', '3.84 + j1.12', pos='left')
    f.comp('Z', 520, 140, 600, 70, 'Z₂', '3.84 + j1.12', pos='right')
    f.comp('Z', 520, 140, 520, 220, 'Z₃', '−1.92 − j2.56', pos='right')
    f.text(440, 56, 'P', 'l b'); f.text(600, 56, 'Q', 'l b'); f.text(520, 240, 'R', 'l b')
    f.dot(440, 70); f.dot(600, 70); f.dot(520, 220)
    f.text(380, 285, 'Then 2 Ω is added in series with Z₁, 3 Ω in series with Z₂; those two arms are in parallel, in series with Z₃.', 's m')
    return f.svg('Delta of two capacitors and a 3 + j4 branch, and its equivalent star')


# ============================================================ Lecture 4
@fig
@shifted(45)
def x_l4_sup1():
    f = Fig(520, 240)
    ty, by = 70, 190
    _vs(f, 60, ty, by, '', '6 V', kind='V'); f.wire((60, ty), (90, ty))
    _hz(f, 'R', 90, 200, ty, '8 Ω', ''); f.wire((200, ty), (260, ty)); f.dot(260, ty)
    _vz(f, 'R', 260, ty, by, '4 Ω', ''); f.dot(260, by)
    f.wire((260, ty), (360, ty)); f.wire((360, ty), (360, 100)); f.comp('I', 360, 160, 360, 100, '3 A', '', pos='right'); f.wire((360, 160), (360, by))
    f.wire((60, by), (360, by)); f.text(260, ty - 14, 'V', 'l b tv')
    return f.svg('One dc voltage source and one dc current source feeding a node')


@fig
@shifted(40)
def x_l4_sup2():
    f = Fig(600, 270)
    ty, by = 60, 215
    for x, kind, lab, val, src in [(70, 'AC', 'E₁', '10∠0° V', 'j4 Ω'), ]:
        pass
    # left branch: E1 + Z1
    f.wire((70, ty), (70, 85)); _vz(f, 'Z', 70, 85, 130, 'Z₁', 'j4 Ω', pos='left'); f.wire((70, 130), (70, 150)); _vs(f, 70, 150, 200, 'E₁', '10∠0° V', pos='left'); f.wire((70, 200), (70, by))
    # middle Z2
    f.wire((250, ty), (250, 85)); _vz(f, 'Z', 250, 85, 190, 'Z₂', 'j4 Ω', pos='right'); f.wire((250, 190), (250, by)); f.cur(212, 110, 212, 160, 'I', (-14, 4))
    # right branch Z3 + E2
    f.wire((430, ty), (430, 85)); _vz(f, 'C', 430, 85, 130, 'Z₃', '−j3 Ω', pos='right', gap=14); f.wire((430, 130), (430, 150)); _vs(f, 430, 150, 200, 'E₂', '5∠0° V', pos='right'); f.wire((430, 200), (430, by))
    f.wire((70, ty), (430, ty)); f.wire((70, by), (430, by)); f.dot(250, ty); f.dot(250, by)
    return f.svg('Three parallel branches: two with sources, one in the middle')


@fig
@shifted(45)
def x_l4_sup3():
    f = Fig(600, 280)
    ty, by = 60, 220
    f.wire((70, ty), (70, 90)); _vz(f, 'Z', 70, 90, 140, 'Z₁', 'j6 Ω', pos='left'); f.wire((70, 140), (70, 160)); _vs(f, 70, 160, 205, 'E', '20∠30° V', pos='left'); f.wire((70, 205), (70, by))
    f.wire((250, ty), (250, 100)); f.comp('I', 250, 180, 250, 100, 'I₁', '2∠0° A', pos='right'); f.wire((250, 180), (250, by))
    f.wire((430, ty), (430, 85)); _vz(f, 'R', 430, 85, 140, 'R', '6 Ω', pos='right'); f.wire((430, 140), (430, 160)); _vz(f, 'C', 430, 160, 205, 'C', '−j8 Ω', pos='right', gap=14); f.wire((430, 205), (430, by))
    f.cur(392, 95, 392, 135, 'I', (-14, 4))
    f.wire((70, ty), (430, ty)); f.wire((70, by), (430, by)); f.dot(250, ty); f.dot(250, by)
    return f.svg('Voltage source with Z1, a current source, and the R and C branch')


@fig
@shifted(40)
def x_l4_dcac():
    f = Fig(700, 300)
    ty, by = 70, 240
    _vs(f, 60, ty + 30, by - 30, 'E₁', '12 V dc', kind='V', pos='left'); f.wire((60, ty + 30), (60, ty)); f.wire((60, by - 30), (60, by))
    f.wire((60, ty), (90, ty)); _hz(f, 'R', 90, 190, ty, 'R₂', '1 kΩ'); f.wire((190, ty), (250, ty))
    f.wire((250, by), (60, by)); f.dot(250, by)
    # second source branch under: E2 via R1 feeding same node from below-left
    f.wire((250, ty), (250, 100)); f.comp('R', 250, 100, 250, 150, '', '') if False else None
    f.wire((250, ty), (250, ty + 20)); _vz(f, 'R', 250, ty + 20, ty + 90, 'R₁', '0.5 kΩ', pos='left'); f.wire((250, ty + 90), (250, ty + 110)); _vs(f, 250, ty + 110, by - 15, 'E₂', '4∠0° V', pos='left'); f.wire((250, by - 15), (250, by))
    f.wire((250, ty), (340, ty)); f.dot(340, ty)
    _vz(f, 'C', 340, ty, by, 'X_C', '10 kΩ', gap=14); f.dot(340, by); f.wire((250, by), (340, by))
    f.wire((340, ty), (430, ty)); f.wire((430, ty), (430, 95)); _vz(f, 'L', 430, 95, 150, 'X_L', '2 kΩ'); f.wire((430, 150), (430, 165)); _vz(f, 'R', 430, 165, 220, 'R₃', '3 kΩ'); f.wire((430, 220), (430, by))
    f.wire((340, by), (430, by))
    f.volt(480, 165, 480, 220, 'v₃', 14, 'tv') if False else f.text(520, 195, 'v₃ across R₃', 's b tv')
    return f.svg('A dc source and an ac source feeding one node with a capacitor and an inductor in series with the load resistor')


@fig
@shifted(45)
def x_l4_thev6():
    f = Fig(600, 230)
    ty, by = 60, 180
    _vs(f, 60, ty, by, 'E', '10∠0° V'); f.wire((60, ty), (90, ty))
    _hz(f, 'L', 90, 200, ty, 'Z₁', 'X_L = 8 Ω'); f.wire((200, ty), (280, ty)); f.dot(280, ty)
    _vz(f, 'C', 280, ty, by, 'Z₂', 'X_C = 2 Ω', gap=14); f.dot(280, by)
    f.wire((280, ty), (360, ty)); f.wire((360, ty), (360, 85)); _vz(f, 'R', 360, 85, 155, 'R', '2 Ω (load)'); f.wire((360, 155), (360, by))
    f.wire((60, by), (360, by))
    f.terminal(280, ty, '', 'top') if False else None
    return f.svg('Source, series inductor, shunt capacitor, and a resistive load')


@fig
@shifted(45)
def x_l4_thev7():
    f = Fig(660, 240)
    ty, by = 60, 190
    _vs(f, 60, ty, by, 'E', '10∠0° V'); f.wire((60, ty), (90, ty))
    _hz(f, 'Z', 90, 200, ty, 'Z_a', '6 + j8 Ω'); f.wire((200, ty), (260, ty)); f.dot(260, ty)
    _vz(f, 'Z', 260, ty, by, 'Z_b', '3 − j4 Ω'); f.dot(260, by)
    f.wire((260, ty), (300, ty)); _hz(f, 'L', 300, 410, ty, 'Z_c', 'j5 Ω'); f.wire((410, ty), (470, ty))
    f.terminal(470, ty, 'a', 'top'); f.terminal(470, by, "a′", 'bottom'); f.wire((60, by), (470, by))
    return f.svg('Source with series Z_a, shunt Z_b, series Z_c, open at terminals a and a-prime')


@fig
@shifted(45)
def x_l4_norton():
    f = Fig(620, 240)
    ty, by = 60, 190
    _vs(f, 60, ty, by, 'E', '20∠0° V'); f.wire((60, ty), (90, ty))
    _hz(f, 'Z', 90, 200, ty, 'Z₁', '3 + j4 Ω'); f.wire((200, ty), (260, ty)); f.dot(260, ty)
    _vz(f, 'C', 260, ty, by, 'Z₂', '−j5 Ω', gap=14); f.dot(260, by)
    f.wire((260, ty), (350, ty), (350, 85)); _vz(f, 'R', 350, 85, 165, 'R_L', '6 Ω'); f.wire((350, 165), (350, by)); f.wire((60, by), (350, by))
    return f.svg('Source, series Z1, shunt capacitor Z2, and a 6 ohm load')


@fig
@shifted(45)
def x_l4_maxp():
    f = Fig(640, 240)
    ty, by = 60, 190
    _vs(f, 60, ty, by, 'E', '9∠0° V'); f.wire((60, ty), (90, ty))
    _hz(f, 'Z', 90, 200, ty, 'Z₁', '6 − j8 Ω'); f.wire((200, ty), (260, ty)); f.dot(260, ty)
    _vz(f, 'L', 260, ty, by, 'Z₂', 'X_L = 8 Ω'); f.dot(260, by)
    f.wire((260, ty), (400, ty), (400, 85)); _vz(f, 'Z', 400, 85, 165, 'Z_L', '?', pos='right'); f.wire((400, 165), (400, by)); f.wire((60, by), (400, by))
    return f.svg('Source with series Z1, shunt inductor, and an adjustable load Z_L')


@fig
@shifted(45)
def x_l4_millman():
    f = Fig(640, 280)
    ty, by = 60, 230
    for x, E, R, lab in [(90, '10 V', '5 Ω', 1), (230, '16 V', '4 Ω', 2), (370, '8 V', '2 Ω', 3)]:
        f.wire((x, ty), (x, 90)); _vz(f, 'R', x, 90, 140, f'R₍{lab}₎' if False else f'R_{lab}', R, pos='right'); f.wire((x, 140), (x, 160))
        if lab == 2: f.comp('V', x, 160, x, 205, f'E_{lab}', E, pos='right')
        else: _vs(f, x, 160, 205, f'E_{lab}', E, kind='V', pos='right')
        f.wire((x, 205), (x, by)); f.dot(x, ty); f.dot(x, by)
    f.wire((90, ty), (460, ty)); f.wire((90, by), (460, by))
    f.dot(370, ty); f.dot(370, by)
    f.wire((460, ty), (460, 105)); _vz(f, 'R', 460, 105, 185, 'R_L', '3 Ω'); f.wire((460, 185), (460, by))
    f.text(230, 262, 'E₂ is connected with the opposite polarity', 's m')
    return f.svg('Three battery branches in parallel feeding a load')


# ============================================================ Lecture 5
@fig
def x_l5_ideal():
    f = Fig(640, 260)
    ty, by = 60, 200
    _vs(f, 70, ty, by, 'V₁', '240 V')
    f.wire((70, ty), (230, ty)); f.wire((70, by), (230, by)) if False else None
    f.wire((70, ty), (240, ty)); f.wire((70, by), (240, by))
    f.transformer(240, 360, ty, by)
    f.wire((360, ty), (500, ty)); f.wire((360, by), (500, by))
    f.wire((500, ty), (500, 85)); _vz(f, 'R', 500, 85, 175, 'Z_L', 'load'); f.wire((500, 175), (500, by))
    f.text(220, 130, 'N_p', 'l b'); f.text(380, 130, 'N_s', 'l b')
    f.text(300, 235, 'a = N_p / N_s = 8', 'l b ty')
    f.cur(110, ty - 14, 170, ty - 14, 'I₁ = 3 A', (0, -8)); f.cur(400, ty - 14, 460, ty - 14, 'I₂ = 24 A', (0, -8))
    return f.svg('Ideal transformer with source and load')


@fig
@shifted(45)
def x_l5_equiv():
    f = Fig(640, 230)
    ty, by = 60, 170
    _vs(f, 60, ty, by, 'V_g', ''); f.wire((60, ty), (90, ty))
    _hz(f, 'R', 90, 190, ty, 'R_e', '5 Ω'); _hz(f, 'L', 190, 300, ty, 'X_e', 'j10 Ω')
    f.wire((300, ty), (350, ty), (350, 80)); _vz(f, 'R', 350, 80, 150, 'a²R_L', '240 Ω'); f.wire((350, 150), (350, by)); f.wire((60, by), (350, by))
    f.cur(110, ty + 36, 170, ty + 36, 'I_p = 10 A', (0, 16))
    return f.svg('Transformer equivalent circuit referred to the primary')


# ============================================================ Lecture 6
@fig
@shifted(45)
def x_l6_series():
    f = Fig(620, 240)
    ty, by = 60, 180
    f.comp('C', 60, ty, 60, by, 'C', '13.33 µF', pos='left', gap=14)
    f.text(60, 215, 'v_C(0) = 200 V', 's b ty')
    f.wire((60, ty), (90, ty)); _hz(f, 'SW', 90, 160, ty, 't = 0', ''); f.wire((160, ty), (190, ty))
    _hz(f, 'R', 190, 300, ty, 'R', '200 Ω'); _hz(f, 'L', 300, 410, ty, 'L', '0.1 H'); f.wire((410, ty), (470, ty), (470, by), (60, by))
    f.cur(190, ty + 34, 260, ty + 34, 'i', (0, 16))
    return f.svg('Charged capacitor discharging through a resistor and an inductor')


@fig
@shifted(45)
def x_l6_parallel():
    f = Fig(620, 240)
    ty, by = 60, 190
    f.wire((60, ty), (460, ty)); f.wire((60, by), (460, by))
    for x, k, lab, val in [(110, 'R', 'R', '1 kΩ'), (260, 'L', 'L', '1 H'), (410, 'C', 'C', '0.167 µF')]:
        f.wire((x, ty), (x, 90)); f.comp(k, x, 90, x, 160, lab, val, pos='right', gap=14 if k == 'C' else None); f.wire((x, 160), (x, by))
        f.dot(x, ty); f.dot(x, by)
    f.text(60, ty - 12, '+  v  −', 'l b tv', 'start')
    return f.svg('Resistor, inductor and capacitor connected in parallel')


# ============================================================ Lecture 7
@fig
@shifted(45)
def x_l7_bandpass():
    f = Fig(700, 240)
    ty, by = 60, 190
    _vs(f, 60, ty, by, 'V_i', '20 mV'); f.wire((60, ty), (90, ty))
    _hz(f, 'L', 90, 180, ty, 'L', '1 mH'); _hz(f, 'R', 180, 270, ty, 'R_l', '2 Ω (coil)'); _hz(f, 'C', 270, 360, ty, 'C', '0.01 µF', gap=14)
    f.wire((360, ty), (480, ty)); f.dot(480, ty)
    _vz(f, 'R', 480, ty, by, 'R', '33 Ω'); f.dot(480, by)
    f.wire((60, by), (480, by)); f.terminal(560, ty, '', 'top') if False else None
    f.wire((480, ty), (560, ty)); f.wire((480, by), (560, by)); f.terminal(560, ty, '', 'top'); f.terminal(560, by, '', 'bottom')
    f.text(600, 128, 'V_o', 'l b tv', 'start')
    return f.svg('Series RLC band-pass filter with the output taken across R')


@fig
def x_l7_rcpair():
    f = Fig(760, 260)
    f.text(190, 18, 'Low-pass (output across C)', 'l b ty'); f.text(570, 18, 'High-pass (output across R)', 'l b ty')
    ty, by = 90, 210
    # LPF
    f.terminal(50, ty, 'V_i', 'top'); f.terminal(50, by, '', 'bottom')
    f.wire((50, ty), (100, ty)); _hz(f, 'R', 100, 210, ty, 'R', '20 kΩ'); f.wire((210, ty), (310, ty)); f.dot(270, ty)
    f.wire((270, ty), (270, 130)); f.comp('C', 270, 130, 270, 190, 'C', '1200 pF', pos='right', gap=14); f.wire((270, 190), (270, by))
    f.wire((50, by), (310, by)); f.terminal(310, ty, 'V_o', 'top'); f.terminal(310, by, '', 'bottom')
    # HPF
    f.terminal(430, ty, 'V_i', 'top'); f.terminal(430, by, '', 'bottom')
    f.wire((430, ty), (460, ty)); _hz(f, 'C', 460, 540, ty, 'C', '1200 pF', gap=14); f.wire((540, ty), (640, ty)); f.dot(600, ty)
    f.wire((600, ty), (600, 120)); _vz(f, 'R', 600, 120, 190, 'R', '20 kΩ'); f.wire((600, 190), (600, by))
    f.wire((430, by), (690, by)); f.terminal(690, ty, 'V_o', 'top'); f.terminal(690, by, '', 'bottom'); f.wire((640, ty), (690, ty))
    return f.svg('RC low-pass and RC high-pass filters with the same R and C')


# ============================================================ Lecture 8
@fig
def x_l8_ydelta():
    f = Fig(640, 320)
    N = (90, 160)
    f.dot(*N); f.text(70, 165, 'n', 'l b', 'end')
    f.comp('AC', 90, 160, 90, 70, 'E_{an}', '', pos='left')
    f.comp('AC', 90, 160, 90, 250, 'E_{bn}', '', pos='left')
    f.comp('AC', 90, 160, 190, 160, 'E_{cn}', '', pos='bottom')
    f.wire((190, 160), (300, 160))
    f.wire((90, 70), (460, 70)); f.wire((90, 250), (460, 250))
    f.text(120, 58, 'a', 'l b'); f.text(120, 238, 'b', 'l b'); f.text(250, 148, 'c', 'l b')
    A, B, C_ = (460, 70), (460, 250), (300, 160)
    f.comp('R', *A, *B, 'R_{ab}', '22 Ω', pos='right')
    f.comp('R', *B, *C_, 'R_{bc}', '22 Ω', pos='bottom')
    f.comp('R', *C_, *A, 'R_{ca}', '22 Ω', pos='top')
    for p in (A, B, C_): f.dot(*p)
    f.text(320, 300, 'Y-connected source (line voltage 208 V) feeding a Δ load', 's m')
    return f.svg('Y-connected three-phase source feeding a delta load of three 22 ohm resistors')
