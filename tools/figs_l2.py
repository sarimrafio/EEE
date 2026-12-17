import math
from svglib import Fig, Axes, Phasors, text

PI = math.pi
D = math.radians


# ------------------------------------------------------------------ 1. R, L, C side by side
def pure_rlc():
    f = Fig(900, 440)
    specs = [
        ('Resistor', 0, 'i in phase with v', 'V = R · I', 'Z = R', 'tg'),
        ('Inductor', -90, 'i lags v by 90°', 'V = jωL · I', 'Z = jωL = j X_L', 'tr'),
        ('Capacitor', 90, 'i leads v by 90°', 'V = I / (jωC)', 'Z = 1/(jωC) = −j X_C', 'tpu'),
    ]
    for k, (name, ph, note, eq, z, c) in enumerate(specs):
        x0 = 20 + k * 295
        f.text(x0 + 140, 28, name, 'l b ' + c)
        ax = Axes(f, x0 + 22, 52, 236, 130, 0, 2 * PI, -1.25, 1.25)
        ax.frame(grid_x=[PI / 2, PI, 1.5 * PI, 2 * PI], grid_y=[-1, 1], xlabel='ωt', ylabel='')
        ax.xticks([(PI, 'π'), (2 * PI, '2π')], y_off=15)
        ax.curve(lambda x: math.sin(x), 'sv')
        ax.curve(lambda x: 0.72 * math.sin(x + D(ph)), 'si')
        f.text(x0 + 140, 214, note, 'l b')
        # phasor diagram
        P = Phasors(f, x0 + 118, 312, 54)
        P.axes(xr=(-.25, 1.35), yr=(-1.25, 1.25), lab=False)
        P.vec(1.0, 0, 'V', 'sv', 'fv', 'tv', ldx=-2, ldy=-9)
        P.polar(0.72, ph, 'I', cls='si', fcls='fi', tcls='ti', ldx=10 if ph != 0 else 4, ldy=(4 if ph == -90 else (-2 if ph == 90 else 18)), anchor='start')
        f.text(x0 + 140, 392, eq, 'l b')
        f.text(x0 + 140, 418, z, 's m')
    f.text(450, 14, '', 's')
    return f.svg('Voltage and current in a resistor, inductor and capacitor')


# ------------------------------------------------------------------ 2. reactance vs frequency
def reactance():
    f = Fig(700, 350)
    ax = Axes(f, 70, 40, 560, 250, 0, 200, 0, 100)
    ax.frame(grid_x=[50, 100, 150, 200], grid_y=[25, 50, 75, 100], xlabel='f (Hz)', ylabel='Ω')
    ax.xticks([(50, '50'), (100, '100'), (150, '150'), (200, '200')], y_off=18)
    ax.yticks([(25, '25'), (50, '50'), (75, '75'), (100, '100')])
    L, C = 0.05, 50e-6
    ax.curve(lambda x: 2 * PI * x * L, 'sr', x0=0)
    ax.curve(lambda x: 1 / (2 * PI * x * C) if x > 0 else 999, 'spu', x0=32)
    ax.hline(40, 'sg dash')
    ax.label(198, 29, 'R = 40 Ω  (does not care about f)', 's tg', 'end')
    ax.label(188, 2 * PI * 188 * L, 'X_L = 2πfL', 'l b tr', 'end', dx=-6, dy=-10)
    ax.label(35, 1 / (2 * PI * 35 * C), 'X_C = 1/(2πfC)', 'l b tpu', 'start', dx=10, dy=6)
    f0 = 1 / (2 * PI * math.sqrt(L * C))
    xf = 2 * PI * f0 * L
    ax.vline(f0, 'sm dash', y0=0, y1=xf)
    ax.dot(f0, xf, 'fy', 5.5)
    ax.label(f0, 5, 'X_L = X_C at f₀ ≈ 101 Hz', 's ty', 'start', dx=6)
    f.text(135, 332, 'At f → 0 (DC): L is a plain wire, C is a gap', 's m')
    f.text(520, 332, 'At very high f: L blocks, C passes', 's m')
    return f.svg('Reactance of an inductor and a capacitor against frequency')


# ------------------------------------------------------------------ 3. power waveforms
def power_rlc():
    f = Fig(900, 330)
    for k, (name, ph, c) in enumerate([('Resistor', 0, 'tg'), ('Inductor', -90, 'tr'), ('Capacitor', 90, 'tpu')]):
        x0 = 20 + k * 295
        f.text(x0 + 140, 24, name, 'l b ' + c)
        ax = Axes(f, x0 + 22, 46, 236, 190, 0, 2 * PI, -1.15, 1.25)
        ax.frame(grid_x=[PI, 2 * PI], grid_y=[], xlabel='ωt', ylabel='')
        fp = lambda x: math.sin(x) * math.sin(x + D(ph))
        ax.fill(lambda x: max(fp(x), 0), 0, 2 * PI, 0, 'fillp')
        ax.fill(lambda x: min(fp(x), 0), 0, 2 * PI, 0, 'fillg')
        ax.curve(lambda x: math.sin(x), 'sm thin')
        ax.curve(lambda x: math.sin(x + D(ph)), 'sm thin dash')
        ax.curve(fp, 'sp')
        if ph == 0:
            f.text(x0 + 140, 262, 'p is never negative', 'l b')
            f.text(x0 + 140, 284, 'average power = ½ V_m I_m  (all of it is used)', 's m')
        else:
            f.text(x0 + 140, 262, 'p swings + and −, equally', 'l b')
            f.text(x0 + 140, 284, 'average power = 0  (energy borrowed, then returned)', 's m')
    f.text(450, 312, 'pink = energy flowing INTO the element   ·   green = energy flowing BACK to the source   ·   thin grey = v and i', 's m')
    return f.svg('Instantaneous power in R, L and C')


# ------------------------------------------------------------------ 4. series RLC circuit + phasor diagram
def series_circuit():
    f = Fig(900, 340)
    ty, by = 90, 240
    xs = 60
    # source
    f.AC(xs, by, xs, ty, 'V', pos='left')
    f.wire((xs, ty), (110, ty))
    f.R(110, ty, 200, ty, 'R', pos='top')
    f.Lc(200, ty, 290, ty, 'L', pos='top')
    f.Cc(290, ty, 380, ty, 'C', pos='top', gap=14)
    f.wire((380, ty), (420, ty), (420, by), (xs, by))
    f.cur(120, ty - 40, 180, ty - 40, 'I', (0, -10), 'ti') if False else None
    f.arrow(75, ty - 34, 135, ty - 34, 'si', 'fi', 9); f.text(105, ty - 42, 'I', 'l b ti')
    for xm, nm, expr, c in [(155, 'V_R', '= R I', 'tg'), (245, 'V_L', '= jωL I', 'tr'), (335, 'V_C', '= I / jωC', 'tpu')]:
        f.text(xm, ty + 52, nm, 'l b ' + c)
        f.text(xm, ty + 72, expr, 's m')
    f.text(240, ty + 150, 'Same current I through all three', 'l b ti')
    f.text(240, ty + 170, 'KVL:  V = V_R + V_L + V_C   (add the PHASORS)', 's m')
    # phasor diagram, current as reference
    P = Phasors(f, 560, 255, 30)
    P.axes(xr=(-.4, 8.8), yr=(-2.6, 6.8), lab=False)
    P.vec(5, 0, 'V_R  (in phase with I)', 'sg', 'fg', 'tg', ldx=-4, ldy=20, anchor='middle', head=10)
    P.vec(0, 6, 'V_L', 'sr', 'fr', 'tr', start=(5, 0), ldx=10, ldy=4, head=10)
    P.vec(0, -3, 'V_C', 'spu', 'fpu', 'tpu', start=(5, 6), ldx=10, ldy=10, head=10)
    P.vec(5, 3, 'V = V_R + j(V_L − V_C)', 'sv', 'fv', 'tv', ldx=-60, ldy=-22, anchor='end', head=11)
    P.dash(5, 3, 5, 0, 'sm dash')
    P.angle(1.8, 0, 31, 'φ', cls='sy', tcls='l b ty')
    f.text(660, 22, 'Phasor diagram (I is the reference)', 'l b')
    f.text(660, 42, 'Here V_L > V_C, so the circuit is inductive', 's m')
    return f.svg('Series RLC circuit and its phasor diagram')


# ------------------------------------------------------------------ 5. impedance triangles
def imp_triangles():
    f = Fig(900, 330)
    cases = [
        ('Inductive  (X_L > X_C)', 3, 3.6, 'φ > 0:  i LAGS v', 'tr'),
        ('Capacitive  (X_C > X_L)', 3, -3.6, 'φ < 0:  i LEADS v', 'tpu'),
        ('Resistive  (X_L = X_C)', 3.8, 0, 'φ = 0:  i IN PHASE with v', 'tg'),
    ]
    for k, (title, r, x, note, c) in enumerate(cases):
        x0 = 35 + k * 295
        f.text(x0 + 110, 28, title, 'l b ' + c)
        oy = 150 if x >= 0 else 110
        if x == 0: oy = 130
        P = Phasors(f, x0 + 10, oy, 42)
        P.vec(r, 0, 'R', 'sg', 'fg', 'tg', ldx=-4, ldy=(18 if x >= 0 else -9), anchor='middle')
        if x != 0:
            P.vec(0, x, 'jX', 'sy', 'fy', 'ty', start=(r, 0), ldx=10, ldy=(4), head=10)
            P.vec(r, x, 'Z', 'sv', 'fv', 'tv', ldx=(-8 if x > 0 else -8), ldy=(-6 if x > 0 else 18), anchor='end', head=11)
            P.angle(1.1, 0, math.degrees(math.atan2(x, r)), 'φ', cls='sm', tcls='l b')
        else:
            f.text(x0 + 10 + 42 * r / 2, oy + 38, 'Z = R  (X = 0)', 's m')
        f.text(x0 + 110, 262, note, 'l b')
        f.text(x0 + 110, 286, 'Z = R + jX', 's m')
    f.text(450, 318, '|Z| = √(R² + X²)      φ = tan⁻¹(X / R)      X = X_L − X_C', 'l b tv')
    return f.svg('The three possible impedance triangles')


# ------------------------------------------------------------------ 6. power triangles
def power_triangles():
    f = Fig(900, 340)
    for k, (title, q, nm, note, c) in enumerate([
            ('Inductive load  (current lags)', 1, 'Q  (reactive, var)', 'PF is "lagging"', 'tr'),
            ('Capacitive load  (current leads)', -1, 'Q  (reactive, var)', 'PF is "leading"', 'tpu')]):
        x0 = 40 + k * 440
        f.text(x0 + 180, 28, title, 'l b ' + c)
        oy = 215 if q > 0 else 120
        P = Phasors(f, x0 + 40, oy, 60)
        P.vec(4.5, 0, 'P = VI cos φ   (W, real / active)', 'sg', 'fg', 'tg', ldx=-4, ldy=(22 if q > 0 else -10), anchor='middle')
        P.vec(0, 2.6 * q, 'Q = VI sin φ   (var)', 'sy', 'fy', 'ty', start=(4.5, 0), ldx=10, ldy=(4 if q > 0 else 4), head=10)
        P.vec(4.5, 2.6 * q, 'S = VI   (VA, apparent)', 'sp', 'fp', 'tp', ldx=-10, ldy=(-14 if q > 0 else 24), anchor='end', head=11)
        P.angle(1.0, 0, math.degrees(math.atan2(2.6 * q, 4.5)), 'φ', cls='sm', tcls='l b')
        f.text(x0 + 180, 305, note + '    PF = cos φ = P / S', 's m')
    return f.svg('Power triangles for inductive and capacitive loads')


# ------------------------------------------------------------------ 7. power factor correction
def pfc():
    f = Fig(900, 380)
    ty, by = 90, 270
    # circuit
    f.AC(50, by, 50, ty, 'V', pos='left')
    f.wire((50, ty), (150, ty)); f.wire((50, by), (150, by))
    # load branch
    f.wire((150, ty), (230, ty)); f.wire((150, by), (230, by))
    f.add(f'<rect x="165" y="{ty+38}" width="110" height="{by-ty-76}" rx="8" class="bx"/>')
    f.wire((220, ty), (220, ty + 38)); f.wire((220, by), (220, by - 38))
    f.text(220, 175, 'Load', 'l b'); f.text(220, 197, 'motor, etc.', 's m'); f.text(220, 216, 'P  and  Q₁ (lagging)', 's m tr')
    f.wire((220, ty), (330, ty)); f.wire((220, by), (330, by))
    # capacitor branch
    f.wire((330, ty), (330, ty + 30))
    f.Cc(330, ty + 30, 330, by - 30, 'C', pos='right', gap=14)
    f.wire((330, by - 30), (330, by))
    f.add(f'<rect x="305" y="{ty+20}" width="95" height="{by-ty-40}" rx="8" class="fn sg dash" />')
    f.text(352, by + 24, 'added in PARALLEL', 's tg b')
    f.arrow(80, ty - 18, 130, ty - 18, 'si', 'fi', 9); f.text(105, ty - 28, 'I (source)', 's ti b')
    f.arrow(238, ty - 18, 288, ty - 18, 'sr', 'fr', 9) if False else None
    f.text(190, ty - 12, 'I_load', 's tr b')
    f.text(352, ty + 12, 'I_C leads V by 90°', 's tpu b')
    f.text(200, 340, 'Capacitor supplies the load\'s reactive power locally', 'l b')
    # power triangle
    P = Phasors(f, 540, 300, 24)
    s = 24
    P.vec(5, 0, 'P = 5 kW (unchanged)', 'sg', 'fg', 'tg', ldx=0, ldy=22, anchor='middle')
    P.dash(5, 0, 5, 6.667, 'sr dash')
    P.dash(5, 0, 5, 1.644, 'sy dash') if False else None
    P.vec(0, 1.644, '', 'sg thin', 'fg', 'tg', start=(5, 0), head=8)
    # Q2 (remaining) and Qc (removed)
    f.text(P.P(5, 0.8)[0] + 12, P.P(5, 0.8)[1] + 4, 'Q₂ = 1.64 kvar (left over)', 's tg b', 'start')
    P.vec(0, 6.667 - 1.644, '', 'spu', 'fpu', 'tpu', start=(5, 1.644), head=9)
    f.text(P.P(5, 4.2)[0] + 12, P.P(5, 4.2)[1] + 4, 'Q_C = 5.02 kvar', 's tpu b', 'start')
    f.text(P.P(5, 4.2)[0] + 12, P.P(5, 4.2)[1] + 22, '(supplied by capacitor)', 's m', 'start')
    P.vec(5, 6.667, '', 'sr', 'fr', 'tr', head=10)
    f.text(P.P(2.5, 3.4)[0] - 8, P.P(2.5, 3.4)[1] - 8, 'S₁ = 8.33 kVA', 's tr b', 'end')
    P.vec(5, 1.644, '', 'sg', 'fg', 'tg', head=10)
    f.text(P.P(2.6, 0.9)[0], P.P(2.6, 0.9)[1] - 30, 'S₂ = 5.26 kVA', 's tg b', 'middle')
    P.angle(1.5, 0, 53.13, 'φ₁', cls='sr', tcls='l b tr', ldx=-6, ldy=-4)
    P.angle(2.3, 0, 18.2, 'φ₂', cls='sg', tcls='l b tg', ldx=8, ldy=8)
    f.text(700, 34, 'Power triangle before and after', 'l b')
    f.text(700, 56, 'Same real power P, smaller apparent power S', 's m')
    return f.svg('Power factor correction with a parallel capacitor')


# ------------------------------------------------------------------ 8. parallel RLC + phasors
def parallel_circuit():
    f = Fig(900, 340)
    ty, by = 70, 270
    f.AC(60, by, 60, ty, 'V', pos='left')
    f.wire((60, ty), (360, ty)); f.wire((60, by), (360, by))
    for x, kind, lab in [(150, 'R', 'R'), (250, 'L', 'L'), (350, 'C', 'C')]:
        f.wire((x, ty), (x, ty + 40)); f.wire((x, by - 40), (x, by))
        f.comp(kind, x, ty + 40, x, by - 40, lab, pos='right', gap=14 if kind == 'C' else None)
        f.dot(x, ty); f.dot(x, by)
    f.arrow(86, ty - 16, 136, ty - 16, 'si', 'fi', 9); f.text(110, ty - 24, 'I', 'l b ti')
    for x, nm, c in [(150, 'I_R', 'tg'), (250, 'I_L', 'tr'), (350, 'I_C', 'tpu')]:
        f.arrow(x - 22, ty + 4, x - 22, ty + 34, {'tg': 'sg', 'tr': 'sr', 'tpu': 'spu'}[c], {'tg': 'fg', 'tr': 'fr', 'tpu': 'fpu'}[c], 8)
        f.text(x - 30, ty + 24, nm, 's b ' + c, 'end')
    f.text(250, 312, 'Same voltage V across every branch', 'l b tv')
    f.text(250, 332, 'KCL:  I = I_R + I_L + I_C   (add the PHASORS)', 's m')
    # phasors: V reference
    P = Phasors(f, 520, 190, 30)
    P.axes(xr=(-.4, 9.5), yr=(-5.8, 3.2), lab=False)
    P.vec(5, 0, 'I_R  (in phase with V)', 'sg', 'fg', 'tg', ldx=-4, ldy=-10, anchor='middle', head=10)
    P.vec(0, -5, 'I_L  (lags V by 90°)', 'sr', 'fr', 'tr', start=(5, 0), ldx=10, ldy=4, head=10)
    P.vec(0, 2, 'I_C  (leads V by 90°)', 'spu', 'fpu', 'tpu', start=(5, -5), ldx=10, ldy=-2, head=10)
    P.vec(5, -3, 'I', 'si', 'fi', 'ti', ldx=-8, ldy=22, anchor='end', head=11)
    P.angle(2.0, 0, -31, 'φ', cls='sy', tcls='l b ty', ldx=2, ldy=2)
    f.text(690, 28, 'Phasor diagram (V is the reference)', 'l b')
    f.text(690, 48, 'Here I_L > I_C: overall inductive, I lags V', 's m')
    return f.svg('Parallel RLC circuit and its phasor diagram')


# ------------------------------------------------------------------ 9. series-parallel example circuit
def ser_par_example():
    f = Fig(780, 300)
    ty, by = 80, 230
    f.AC(60, by, 60, ty, '100∠0° V', pos='left')
    f.wire((60, ty), (110, ty))
    f.R(110, ty, 200, ty, 'R₁', '10 Ω', pos='top')
    f.Lc(200, ty, 290, ty, 'L', 'X_L = 20 Ω', pos='top')
    f.wire((290, ty), (400, ty))
    f.dot(400, ty)
    f.node(400, ty, 'A', 'top')
    # parallel
    f.wire((400, ty), (520, ty))
    for x, kind, lab, val in [(400, 'R', 'R₂', '30 Ω'), (520, 'C', 'C', 'X_C = 40 Ω')]:
        f.wire((x, ty), (x, ty + 28))
        f.comp(kind, x, ty + 28, x, by - 28, lab, val, pos='right', gap=14 if kind == 'C' else None)
        f.wire((x, by - 28), (x, by))
    f.wire((60, by), (520, by))
    f.dot(400, by); f.dot(520, by)
    f.text(460, 270, 'Z₂ ∥ Z₃', 's m ty')
    f.add('<rect x="380" y="64" width="170" height="182" rx="10" class="fn sy dash"/>')
    return f.svg('Series-parallel AC circuit')


FIGS = {
    'l2_pure_rlc': pure_rlc, 'l2_reactance': reactance, 'l2_power_rlc': power_rlc,
    'l2_series_circuit': series_circuit, 'l2_imp_triangles': imp_triangles,
    'l2_power_triangles': power_triangles, 'l2_pfc': pfc, 'l2_parallel_circuit': parallel_circuit,
    'l2_ser_par_example': ser_par_example,
}
