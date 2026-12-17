import math
from svglib import Fig, Axes, Phasors, text


# ------------------------------------------------------------------ 1. black box -> Thevenin / Norton
def black_box():
    f = Fig(900, 330)
    ty, by = 100, 250
    # linear network box
    f.rect(40, 70, 160, 210, 'bx')
    f.text(120, 150, 'Any linear', 'l b'); f.text(120, 172, 'two-terminal', 'l b'); f.text(120, 194, 'network', 'l b')
    f.text(120, 226, 'sources, R, L, C,', 's m'); f.text(120, 242, 'dependent sources', 's m')
    f.wire((200, ty), (260, ty)); f.wire((200, by), (260, by))
    f.terminal(260, ty, 'a', 'right'); f.terminal(260, by, 'b', 'right')
    f.text(150, 312, 'What a load sees', 'l b')
    f.text(290, 185, '≡', 'xl b ty')
    # Thevenin
    f.comp('V', 360, by, 360, ty + 20, 'V_{Th}', '', pos='left', pol=1)
    f.wire((360, ty + 20), (360, ty)); f.wire((360, ty), (400, ty))
    f.comp('Z', 400, ty, 520, ty, 'Z_{Th}', '', pos='top')
    f.wire((520, ty), (560, ty)); f.wire((360, by), (560, by))
    f.terminal(560, ty, 'a', 'right'); f.terminal(560, by, 'b', 'right')
    f.text(460, 312, 'Thévenin: voltage source + Z in series', 'l b')
    # Norton
    f.comp('I', 660, by, 660, ty + 20, 'I_N', '', pos='left', pol=1)
    f.wire((660, ty + 20), (660, ty)); f.wire((660, ty), (790, ty)); f.wire((660, by), (790, by))
    f.dot(740, ty); f.dot(740, by)
    f.wire((740, ty), (740, ty + 28)); f.comp('Z', 740, ty + 28, 740, by - 28, 'Z_N', '', pos='right'); f.wire((740, by - 28), (740, by))
    f.wire((790, ty), (830, ty)); f.wire((790, by), (830, by))
    f.terminal(830, ty, 'a', 'right'); f.terminal(830, by, 'b', 'right')
    f.text(740, 312, 'Norton: current source ∥ Z', 'l b')
    f.text(300, 40, 'Z_{Th} = Z_N', 'l b ty'); f.text(520, 40, 'V_{Th} = I_N · Z_{Th}', 'l b ty'); f.text(740, 40, 'I_N = V_{Th} / Z_{Th}', 'l b ty')
    return f.svg('A linear two-terminal network replaced by its Thevenin or Norton equivalent')


# ------------------------------------------------------------------ 2. superposition
def _super_circ(f, e1, e2, title):
    ty, by = 60, 220
    if e1:
        f.comp('V', 60, by, 60, ty, 'E₁', '', pos='left', pol=1)
    else:
        f.wire((60, by), (60, ty)); f.text(74, 138, 'E₁ → 0', 's b ty', 'start'); f.text(74, 154, '(short circuit)', 's m', 'start')
    f.comp('Z', 60, ty, 300, ty, 'Z₁', '', pos='top')
    f.wire((300, ty), (300, ty + 40)); f.comp('Z', 300, ty + 40, 300, by - 40, 'Z₃', '', pos='right'); f.wire((300, by - 40), (300, by))
    f.comp('Z', 300, ty, 540, ty, 'Z₂', '', pos='top')
    if e2:
        f.comp('V', 540, by, 540, ty, 'E₂', '', pos='right', pol=1)
    else:
        f.wire((540, by), (540, ty)); f.text(526, 138, 'E₂ → 0', 's b ty', 'end'); f.text(526, 154, '(short circuit)', 's m', 'end')
    f.wire((60, by), (540, by))
    f.dot(300, ty); f.dot(300, by)
    f.arrow(278, 112, 278, 160, 'si', 'fi', 9)
    f.text(266, 142, 'I₃', 'l b ti', 'end')
    f.text(300, 262, title, 'l b')


def superposition():
    f = Fig(900, 560)
    f.add('<g transform="translate(150 0)">')
    _super_circ(f, True, True, 'Full circuit: both sources on')
    f.add('</g>')
    f.add('<g transform="translate(14 282) scale(0.72)">')
    _super_circ(f, True, False, 'Step 1: only E₁ acts  →  I₃′')
    f.add('</g>')
    f.add('<g transform="translate(458 282) scale(0.72)">')
    _super_circ(f, False, True, 'Step 2: only E₂ acts  →  I₃″')
    f.add('</g>')
    f.text(450, 532, 'Final answer:   I₃ = I₃′ + I₃″   (add the PHASORS, not the magnitudes)', 'l b ty')
    return f.svg('Superposition: the circuit with both sources, then with each source acting alone')


# ------------------------------------------------------------------ 3. Thevenin steps
def _th_circ(f, src, shunt_open=False, term=True, load=False):
    ty, by = 60, 220
    if src == 'on':
        f.comp('V', 60, by, 60, ty, 'E', '', pos='left', pol=1)
    else:
        f.wire((60, by), (60, ty)); f.text(74, 138, 'E → 0', 's b ty', 'start'); f.text(74, 154, '(short circuit)', 's m', 'start')
    f.comp('R', 60, ty, 220, ty, 'R', '', pos='top')
    f.wire((220, ty), (220, ty + 40)); f.comp('C', 220, ty + 40, 220, by - 40, 'C', '', pos='right', gap=14); f.wire((220, by - 40), (220, by))
    f.dot(220, ty); f.dot(220, by)
    f.Lc(220, ty, 380, ty, 'L', '', pos='top')
    f.wire((380, ty), (430, ty)); f.wire((60, by), (430, by))
    f.terminal(430, ty, 'a', 'right'); f.terminal(430, by, 'b', 'right')


def thev_steps():
    f = Fig(900, 570)
    f.add('<g transform="translate(0 0)">')
    _th_circ(f, 'on')
    f.text(215, 262, 'Original network (load removed)', 'l b')
    f.text(215, 282, '24∠0° V,  R = 6 Ω,  X_C = 12 Ω,  X_L = 4 Ω', 's m')
    f.add('</g>')
    f.text(520, 70, 'Step 1  Remove the load, mark a and b.', 's b', 'start')
    f.text(520, 100, 'Step 2  Z_{Th}: turn sources OFF', 's b', 'start')
    f.text(520, 120, '(voltage source → short, current source → open)', 's m', 'start')
    f.text(520, 148, '            and look into a–b.', 's m', 'start')
    f.text(520, 178, 'Step 3  V_{Th}: leave sources ON,', 's b', 'start')
    f.text(520, 198, 'measure the open-circuit voltage a–b.', 's m', 'start')
    f.text(520, 228, 'Step 4  Draw V_{Th} in series with Z_{Th},', 's b', 'start')
    f.text(520, 248, 'reconnect the load.', 's m', 'start')
    f.add('<g transform="translate(10 310) scale(0.84)">')
    _th_circ(f, 'off')
    f.text(215, 262, 'Z_{Th} = (6 ∥ −j12) + j4', 'l b ty')
    f.text(215, 284, '= 4.8 + j1.6 Ω', 'l b ty')
    f.add('</g>')
    f.add('<g transform="translate(460 310) scale(0.84)">')
    _th_circ(f, 'on')
    f.text(215, 262, 'V_{Th} = E · (−j12)/(6 − j12)', 'l b ty')
    f.text(215, 284, '= 21.47∠−26.57° V', 'l b ty')
    f.add('</g>')
    return f.svg('Finding a Thevenin equivalent in four steps')


# ------------------------------------------------------------------ 4. maximum power transfer curve
def mpt_curve():
    f = Fig(760, 380)
    V2, Rth = 21.466 ** 2, 4.8
    ax = Axes(f, 70, 30, 640, 290, 0, 20, 0, 26)
    ax.frame(grid_x=[5, 10, 15, 20], grid_y=[6, 12, 18, 24], xlabel='R_L (Ω)', ylabel='P (W)')
    ax.xticks([(0, '0'), (5, '5'), (10, '10'), (15, '15'), (20, '20')], y_off=18)
    ax.yticks([(6, '6'), (12, '12'), (18, '18'), (24, '24')])
    ax.curve(lambda R: V2 * R / ((Rth + R) ** 2), 'sg', x0=0.01)
    ax.curve(lambda R: V2 * R / ((Rth + R) ** 2 + 3.0 ** 2), 'sr', x0=0.01)
    ax.vline(Rth, 'sm dash', y0=0, y1=24)
    ax.dot(Rth, 24, 'fy', 6)
    ax.label(Rth + 0.4, 24.6, 'peak 24 W at R_L = R_{Th} = 4.8 Ω', 'l b ty', 'start')
    ax.label(14.5, 8.6, 'reactances cancelled (X_L = −X_{Th})', 's b tg', 'start')
    ax.label(14.5, 5.7, 'X_L + X_{Th} = 3 Ω left over: lower peak', 's b tr', 'start')
    f.text(380, 360, 'P = |V_{Th}|² R_L / [ (R_{Th} + R_L)² + (X_{Th} + X_L)² ]', 'l b')
    return f.svg('Load power against load resistance with a Thevenin source')


# ------------------------------------------------------------------ 5. Millman
def millman():
    f = Fig(900, 340)
    ty, by = 80, 270
    # left: three source branches + load
    xs = [70, 190, 310]
    labs = [('E₁', 'R₁', 1), ('E₂', 'R₂', -1), ('E₃', 'R₃', 1)]
    for x, (e, r, pol) in zip(xs, labs):
        f.dot(x, ty); f.dot(x, by)
        f.comp('R', x, ty, x, 140, r, '', pos='right')
        f.comp('V', x, by, x, 170, e, '', pos='left', pol=pol)
        f.wire((x, 140), (x, 170))
    f.wire((xs[0], ty), (430, ty)); f.wire((xs[0], by), (430, by))
    f.wire((430, ty), (430, 105)); f.comp('R', 430, 105, 430, 225, 'R_L', '', pos='right'); f.wire((430, 225), (430, by))
    f.dot(430, ty); f.dot(430, by)
    f.text(250, 316, 'Parallel branches, each a source with its own R', 's m')
    f.arrow(500, 170, 560, 170, 'sy', 'fy', 10); f.text(530, 150, 'Millman', 'l b ty')
    # right: equivalent
    f.comp('V', 640, by, 640, 170, 'E_{eq}', '', pos='left', pol=1); f.wire((640, 170), (640, ty))
    f.comp('R', 640, ty, 780, ty, 'R_{eq}', '', pos='top')
    f.wire((780, ty), (830, ty)); f.wire((830, ty), (830, 105)); f.comp('R', 830, 105, 830, 225, 'R_L', '', pos='right'); f.wire((830, 225), (830, by))
    f.wire((640, by), (830, by))
    f.text(740, 316, 'One source, one resistor', 's m')
    f.text(450, 22, 'E_{eq} = (E₁/R₁ + E₂/R₂ + E₃/R₃) / (1/R₁ + 1/R₂ + 1/R₃)', 'l b ty'); f.text(450, 44, 'R_{eq} = 1 / (1/R₁ + 1/R₂ + 1/R₃)', 'l b ty')
    return f.svg('Millman theorem: parallel source branches replaced by a single equivalent source')


FIGS = {
    'l4_black_box': black_box, 'l4_superposition': superposition, 'l4_thev_steps': thev_steps,
    'l4_mpt_curve': mpt_curve, 'l4_millman': millman,
}
