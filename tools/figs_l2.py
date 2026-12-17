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
    f = Fig(900, 360)
    ty, by = 90, 235
    xs = 60
    f.AC(xs, by, xs, ty, 'V', pos='left')
    f.wire((xs, ty), (110, ty))
    f.R(110, ty, 200, ty, 'R', pos='top')
    f.Lc(200, ty, 290, ty, 'L', pos='top')
    f.Cc(290, ty, 380, ty, 'C', pos='top', gap=14)
    f.wire((380, ty), (420, ty), (420, by), (xs, by))
    f.arrow(75, ty - 34, 135, ty - 34, 'si', 'fi', 9); f.text(105, ty - 42, 'I', 'l b ti')
    for xm, nm, expr, c in [(155, 'V_R', '= R I', 'tg'), (245, 'V_L', '= jωL I', 'tr'), (335, 'V_C', '= I / jωC', 'tpu')]:
        f.text(xm, ty + 48, nm, 'l b ' + c)
        f.text(xm, ty + 68, expr, 's m')
    f.text(240, by + 40, 'Same current I through all three', 'l b ti')
    f.text(240, by + 62, 'KVL:  V = V_R + V_L + V_C   (add the PHASORS)', 's m')
    # phasor diagram, current as reference
    P = Phasors(f, 540, 300, 30)
    P.axes(xr=(-.4, 8.8), yr=(-1.6, 7.0), lab=False)
    P.vec(5, 0, '', 'sg', 'fg', 'tg', head=10)
    f.text(P.P(2.5, 0)[0], P.P(2.5, 0)[1] + 20, 'V_R  (in phase with I)', 'l b tg')
    P.vec(0, 6, '', 'sr', 'fr', 'tr', start=(5, 0), head=10)
    f.text(P.P(5, 4.8)[0] - 10, P.P(5, 4.8)[1] + 4, 'V_L', 'l b tr', 'end')
    # V_C drawn beside V_L (same direction would hide it), joined by thin dashes
    P.dash(5, 6, 5.9, 6, 'sm dash'); P.dash(5.9, 3, 5, 3, 'sm dash')
    P.vec(0, -3, '', 'spu', 'fpu', 'tpu', start=(5.9, 6), head=10)
    f.text(P.P(5.9, 4.5)[0] + 10, P.P(5.9, 4.5)[1] + 4, 'V_C', 'l b tpu', 'start')
    P.vec(5, 3, '', 'sv', 'fv', 'tv', head=11)
    f.text(P.P(2.5, 1.5)[0] - 6, P.P(2.5, 1.5)[1] - 12, 'V', 'xl b tv', 'end')
    P.dash(5, 3, 5, 0, 'sm dash')
    P.angle(1.7, 0, 31, '', cls='sy')
    f.text(P.P(2.2, 0.35)[0] + 4, P.P(2.2, 0.35)[1] - 2, 'φ', 'l b ty', 'start')
    f.text(P.P(5.9, 3)[0] + 54, P.P(5.9, 3)[1] + 56, '', 's')
    f.text(690, 26, 'Phasor diagram (I is the reference)', 'l b')
    f.text(690, 46, 'V_L > V_C here, so the circuit is inductive:', 's m')
    f.text(690, 64, 'V = V_R + j (V_L − V_C),   φ > 0', 's m ty')
    return f.svg('Series RLC circuit and its phasor diagram')


# ------------------------------------------------------------------ 5. impedance triangles
def imp_triangles():
    f = Fig(900, 390)
    base = 190
    cases = [
        ('Inductive   (X_L > X_C)', 3.0, 3.4, 'φ > 0 :  i LAGS v', 'tr'),
        ('Capacitive   (X_C > X_L)', 3.0, -3.4, 'φ < 0 :  i LEADS v', 'tpu'),
        ('Resistive   (X_L = X_C)', 3.4, 0, 'φ = 0 :  i IN PHASE with v', 'tg'),
    ]
    k = 36
    for n, (title, r, x, note, c) in enumerate(cases):
        x0 = 60 + n * 290
        f.text(x0 + 80, 30, title, 'l b ' + c)
        P = Phasors(f, x0, base, k)
        P.vec(r, 0, '', 'sg', 'fg', 'tg', head=10)
        if x != 0:
            P.vec(0, x, '', 'sy', 'fy', 'ty', start=(r, 0), head=10)
            P.vec(r, x, '', 'sv', 'fv', 'tv', head=11)
            th = math.degrees(math.atan2(x, r))
            P.angle(1.0, 0, th, '', cls='sm')
            sg = 1 if x > 0 else -1
            f.text(P.P(r / 2, 0)[0], P.P(r / 2, 0)[1] + (20 if x > 0 else -10), 'R', 'l b tg')
            f.text(P.P(r, x / 2)[0] + 10, P.P(r, x / 2)[1] + 5, 'jX', 'l b ty', 'start')
            f.text(P.P(r / 2, x / 2)[0] - 10, P.P(r / 2, x / 2)[1] + (-6 if x > 0 else 16), 'Z', 'xl b tv', 'end')
            f.text(P.P(1.35, 0.25 * sg)[0] + 2, P.P(1.35, 0.25 * sg)[1] + (-2 if x > 0 else 14), 'φ', 'l b')
        else:
            f.text(P.P(r / 2, 0)[0], P.P(r / 2, 0)[1] + 22, 'R  =  Z', 'l b tg')
        f.text(x0 + 80, 336, note, 'l b')
        f.text(x0 + 80, 358, 'Z = R + jX', 's m')
    f.text(450, 384, '|Z| = √(R² + X²)       φ = tan⁻¹(X / R)       X = X_L − X_C', 'l b tv')
    return f.svg('The three possible impedance triangles')


# ------------------------------------------------------------------ 6. power triangles
def power_triangles():
    f = Fig(900, 380)
    base = 190
    k = 50
    for n, (title, q, note, c) in enumerate([
            ('Inductive load  (current lags voltage)', 1, 'PF is "lagging"', 'tr'),
            ('Capacitive load  (current leads voltage)', -1, 'PF is "leading"', 'tpu')]):
        x0 = 40 + n * 450
        f.text(x0 + 200, 28, title, 'l b ' + c)
        P = Phasors(f, x0, base, k)
        Pw, Qh = 4.0, 2.4
        P.vec(Pw, 0, '', 'sg', 'fg', 'tg', head=10)
        P.vec(0, Qh * q, '', 'sy', 'fy', 'ty', start=(Pw, 0), head=10)
        P.vec(Pw, Qh * q, '', 'sp', 'fp', 'tp', head=11)
        th = math.degrees(math.atan2(Qh * q, Pw))
        P.angle(0.9, 0, th, '', cls='sm')
        f.text(P.P(Pw / 2, 0)[0], P.P(Pw / 2, 0)[1] + (22 if q > 0 else -12), 'P = VI cos φ', 'l b tg')
        f.text(P.P(Pw / 2, 0)[0], P.P(Pw / 2, 0)[1] + (40 if q > 0 else -30), 'watts · real / active', 's m')
        f.text(P.P(Pw, Qh * q / 2)[0] + 12, P.P(Pw, Qh * q / 2)[1] + 2, 'Q = VI sin φ', 'l b ty', 'start')
        f.text(P.P(Pw, Qh * q / 2)[0] + 12, P.P(Pw, Qh * q / 2)[1] + 20, 'var · reactive', 's m', 'start')
        f.text(P.P(Pw / 2, Qh * q / 2)[0] - 14, P.P(Pw / 2, Qh * q / 2)[1] + (-34 if q > 0 else 24), 'S = VI', 'xl b tp', 'end')
        f.text(P.P(Pw / 2, Qh * q / 2)[0] - 14, P.P(Pw / 2, Qh * q / 2)[1] + (-16 if q > 0 else 42), 'volt-amperes · apparent', 's m', 'end')
        f.text(P.P(1.35, 0.2 * q)[0], P.P(1.35, 0.2 * q)[1] + (-2 if q > 0 else 14), 'φ', 'l b')
        f.text(x0 + 200, 350, note + '     PF = cos φ = P / S', 'l b')
    return f.svg('Power triangles for inductive and capacitive loads')


# ------------------------------------------------------------------ 7. power factor correction
def pfc():
    f = Fig(900, 390)
    ty, by = 95, 275
    # source and rails
    f.AC(50, by, 50, ty, 'V', pos='left')
    f.wire((50, ty), (390, ty)); f.wire((50, by), (390, by))
    # load branch at x=190
    f.wire((190, ty), (190, 140)); f.wire((190, 230), (190, by))
    f.add('<rect x="140" y="140" width="100" height="90" rx="8" class="bx"/>')
    f.text(190, 178, 'Load', 'l b'); f.text(190, 198, 'P and Q₁', 's tr b'); f.text(190, 216, '(lagging)', 's m')
    f.dot(190, ty); f.dot(190, by)
    # capacitor branch at x=320
    f.wire((320, ty), (320, 150)); f.wire((320, 220), (320, by))
    f.Cc(320, 150, 320, 220, 'C', pos='right', gap=14)
    f.dot(320, ty); f.dot(320, by)
    f.add('<rect x="285" y="122" width="120" height="126" rx="10" class="fn sg dash"/>')
    f.text(345, by + 24, 'added in PARALLEL', 's tg b')
    # currents
    f.arrow(80, ty - 18, 140, ty - 18, 'si', 'fi', 9); f.text(110, ty - 26, 'I  (from source)', 's ti b')
    f.arrow(172, 108, 172, 134, 'sr', 'fr', 8); f.text(166, 126, 'I_load', 's tr b', 'end')
    f.arrow(340, 108, 340, 144, 'spu', 'fpu', 8); f.text(350, 128, 'I_C', 's tpu b', 'start')
    f.text(215, 330, 'The capacitor supplies the load\'s reactive power locally,', 'l b')
    f.text(215, 352, 'so the source no longer has to carry it', 'l b')
    # power triangles
    P = Phasors(f, 560, 300, 28)
    Q1, Q2, W_ = 6.667, 1.644, 5.0
    P.vec(W_, 0, '', 'sg', 'fg', 'tg', head=10)
    f.text(P.P(W_ / 2, 0)[0], P.P(W_ / 2, 0)[1] + 22, 'P = 5 kW   (does not change)', 'l b tg')
    P.vec(0, Q2, '', 'sg thin', 'fg', 'tg', start=(W_, 0), head=7)
    P.vec(0, Q1 - Q2, '', 'spu', 'fpu', 'tpu', start=(W_, Q2), head=10)
    P.vec(W_, Q1, '', 'sr', 'fr', 'tr', head=11)
    P.vec(W_, Q2, '', 'sg', 'fg', 'tg', head=10)
    P.angle(1.6, 0, 53.13, '', cls='sr'); P.angle(2.6, 0, 18.2, '', cls='sg')
    rx = P.P(W_, 0)[0] + 14
    f.text(rx, P.P(0, Q1)[1] + 4, 'Q₁ = 6.67 kvar  (before)', 's tr b', 'start')
    f.text(rx, P.P(0, (Q1 + Q2) / 2)[1] + 4, 'Q_C = 5.02 kvar', 's tpu b', 'start')
    f.text(rx, P.P(0, (Q1 + Q2) / 2)[1] + 22, 'taken over by the capacitor', 's m', 'start')
    f.text(rx, P.P(0, Q2 / 2)[1] + 4, 'Q₂ = 1.64 kvar  (after)', 's tg b', 'start')
    f.text(P.P(W_ / 2, Q1 / 2)[0] - 12, P.P(W_ / 2, Q1 / 2)[1] - 6, 'S₁ = 8.33 kVA', 's tr b', 'end')
    f.text(P.P(3.3, 3.3 * Q2 / W_)[0], P.P(3.3, 3.3 * Q2 / W_)[1] - 14, 'S₂ = 5.26 kVA', 's tg b', 'middle')
    f.text(P.P(0.5, 0)[0] + 2, P.P(0.5, 0)[1] - 16, '', 's')
    f.text(660, 28, 'Power triangle before and after', 'l b')
    f.text(660, 50, 'φ₁ = 53.1° (PF 0.60)   →   φ₂ = 18.2° (PF 0.95)', 's m')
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
    # phasors: V is the reference
    P = Phasors(f, 520, 112, 30)
    P.axes(xr=(-.4, 9.5), yr=(-5.9, 1.8), lab=False)
    P.vec(5, 0, '', 'sg', 'fg', 'tg', head=10)
    f.text(P.P(2.5, 0)[0], P.P(2.5, 0)[1] - 10, 'I_R  (in phase with V)', 'l b tg')
    P.vec(0, -5, '', 'sr', 'fr', 'tr', start=(5, 0), head=10)
    f.text(P.P(5, -1.1)[0] + 12, P.P(5, -1.1)[1] + 4, 'I_L  (lags V by 90°)', 'l b tr', 'start')
    P.dash(5, -5, 5.9, -5, 'sm dash'); P.dash(5.9, -3, 5, -3, 'sm dash')
    P.vec(0, 2, '', 'spu', 'fpu', 'tpu', start=(5.9, -5), head=10)
    f.text(P.P(5.9, -4)[0] + 10, P.P(5.9, -4)[1] + 4, 'I_C  (leads V by 90°)', 'l b tpu', 'start')
    P.vec(5, -3, '', 'si', 'fi', 'ti', head=11)
    f.text(P.P(2.5, -1.5)[0] - 6, P.P(2.5, -1.5)[1] + 22, 'I', 'xl b ti', 'end')
    P.angle(1.7, 0, -31, '', cls='sy')
    f.text(P.P(2.2, -0.45)[0] + 2, P.P(2.2, -0.45)[1] + 16, 'φ', 'l b ty', 'start')
    f.text(690, 28, 'Phasor diagram (V is the reference)', 'l b')
    f.text(690, 48, 'I_L > I_C here: overall inductive, I lags V', 's m')
    return f.svg('Parallel RLC circuit and its phasor diagram')


# ------------------------------------------------------------------ 9. series-parallel example circuit
def ser_par_example():
    f = Fig(860, 310)
    ty, by = 90, 240
    f.add('<g transform="translate(70 0)">')
    f.AC(60, by, 60, ty, 'V', '100∠0° V', pos='left')
    f.wire((60, ty), (110, ty))
    f.R(110, ty, 200, ty, 'R₁', '10 Ω', pos='top')
    f.Lc(200, ty, 290, ty, 'L', 'X_L = 20 Ω', pos='top')
    f.wire((290, ty), (400, ty))
    f.node(400, ty, 'A', 'top')
    f.wire((400, ty), (540, ty))
    for x, kind, lab, val in [(400, 'R', 'R₂', '30 Ω'), (540, 'C', 'C', 'X_C = 40 Ω')]:
        f.wire((x, ty), (x, ty + 28))
        f.comp(kind, x, ty + 28, x, by - 28, lab, val, pos='right', gap=14 if kind == 'C' else None)
        f.wire((x, by - 28), (x, by))
    f.wire((60, by), (540, by))
    f.dot(400, by); f.dot(540, by)
    f.add('<rect x="372" y="52" width="320" height="214" rx="10" class="fn sy dash"/>')
    f.text(532, 292, 'Z₂ ∥ Z₃  (parallel part)', 's m ty')
    f.add('</g>')
    return f.svg('Series-parallel AC circuit')


def h_voltri():
    f = Fig(760, 330)
    k = 1.15
    ph = Phasors(f, 70, 280, k)
    ph.vec(120, 0, 'V_R = 120 V', 'sv', 'fv', 'tv', ldx=0, ldy=20, anchor='middle')
    ph.vec(13.33, 199.55, 'V_{coil} = 200 V', 'si', 'fi', 'ti', start=(120, 0), ldx=14, ldy=4)
    ph.vec(133.33, 199.55, 'V_S = 240 V', 'sp', 'fp', 'tp', ldx=-10, ldy=-8, anchor='end')
    ph.dash(120, 0, 133.33, 0, 'sm dash')
    ph.dash(133.33, 0, 133.33, 199.55, 'sm dash')
    f.text(*ph.P(145, 98), 'I·X_L = 199.6 V', 's m', 'start')
    ph.angle(70, 0, 56.25, '56.25°', 'sy thin', 's b ty', ldx=8, ldy=-6)
    f.rect(430, 40, 310, 230, 'bx')
    f.text(585, 68, 'Three voltmeters, one triangle', 'b ty')
    rows = [('5 A, 240 V supply', 's'), ('R = 120 ÷ 5 = 24 Ω', 's tv'), ('cos φ = (120² + 240² − 200²) ÷ (2·120·240) = 0.556', 's'),
            ('total Z = 240 ÷ 5 = 48 Ω → R+r = 48·0.556 = 26.67 Ω', 's'), ('coil: r = 26.67 − 24 = 2.67 Ω', 's b tg'),
            ('X_L = 48·sin φ = 39.9 Ω → L = 127 mH', 's b tg'), ('coil loss I²r = 66.7 W, coil pf = 0.067', 's b tp')]
    for i, (t, c) in enumerate(rows):
        f.text(585, 100 + 24 * i, t, c)
    return f.svg('Voltage triangle for the iron-cored choke example')

def h_curtri():
    f = Fig(760, 320)
    k = 62
    ph = Phasors(f, 80, 210, k)
    ph.vec(1.5, 0, 'I_R = 1.5 A', 'sv', 'fv', 'tv', ldx=-60, ldy=22, anchor='middle')
    ph.vec(0.677, -0.9905, 'I_{coil} = 1.2 A', 'si', 'fi', 'ti', start=(1.5, 0), ldx=10, ldy=14)
    ph.vec(0, 2.0, 'I_C = 2.0 A', 'sg', 'fg', 'tg', start=(2.177, -0.9905), ldx=10, ldy=-2)
    ph.vec(2.177, 1.0095, 'I = 2.4 A', 'sp', 'fp', 'tp', ldx=-10, ldy=-10, anchor='end')
    ph.dash(0, 0, 4.0, 0, 'sm dash')
    f.text(*ph.P(4.0, 0), 'V (reference)', 's m', 'start')
    ph.angle(1.0, 0, 24.87, '24.9°', 'sy thin', 's b ty', ldx=20, ldy=-12)
    f.rect(470, 40, 270, 190, 'bx')
    f.text(605, 68, 'Currents add tip to tail', 'b ty')
    rows = [('|I|² = (1.5 + x)² + (2.0 − y)² = 2.4²', 's'), ('x² + y² = 1.2²  (coil)', 's'), ('→ 3x − 4y = −0.69', 's m'),
            ('x = 0.677 A, y = 0.990 A', 's b'), ('coil pf = 0.677 ÷ 1.2 = 0.564 lag', 's b tg'), ('total pf = 2.177 ÷ 2.4 = 0.907 lead', 's b tp')]
    for i, (t, c) in enumerate(rows):
        f.text(605, 100 + 24 * i, t, c)
    return f.svg('Current phasors for the parallel R, C and lossy coil problem')

FIGS = {
    'l2_pure_rlc': pure_rlc, 'l2_reactance': reactance, 'l2_power_rlc': power_rlc,
    'l2_series_circuit': series_circuit, 'l2_imp_triangles': imp_triangles,
    'l2_power_triangles': power_triangles, 'l2_pfc': pfc, 'l2_parallel_circuit': parallel_circuit,
    'l2_ser_par_example': ser_par_example,
    'l2_h_voltri': h_voltri, 'l2_h_curtri': h_curtri,
}
