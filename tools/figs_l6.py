import math
from svglib import Fig, Axes, Phasors, text


# ------------------------------------------------------------------ 1. RC charge / discharge
def rc_curves():
    f = Fig(900, 360)
    for k, (x0, title, fn, col, tang) in enumerate([
        (60, 'Charging:  v = V_0 (1 − e^{−t/τ})', lambda x: 1 - math.exp(-x), 'sv', ((0, 0), (1, 1))),
        (500, 'Discharging:  v = V_0 e^{−t/τ}', lambda x: math.exp(-x), 'si', ((0, 1), (1, 0)))]):
        ax = Axes(f, x0, 60, 340, 220, 0, 5.4, 0, 1.08)
        ax.frame(grid_x=[1, 2, 3, 4, 5], grid_y=[0.5, 1], xlabel='t', ylabel='v / V_0')
        ax.xticks([(1, 'τ'), (2, '2τ'), (3, '3τ'), (4, '4τ'), (5, '5τ')], y_off=18)
        ax.yticks([(0.5, '0.5'), (1, '1')])
        ax.curve(fn, col, n=120)
        ax.dot(0, 0, 'fm', 0)
        (a, b), (c, d) = tang
        f.line(ax.X(a), ax.Y(b), ax.X(c), ax.Y(d), 'sm dash')
        for xv, lab in ((1, 0), (2, 1), (3, 2), (5, 3)):
            yv = fn(xv)
            ax.dot(xv, yv, 'fy', 4.5)
            pct = 100 * yv
            ax.label(xv, yv, f'{pct:.1f} %', 's b ty', 'start', 14, 18 if k == 0 else -10)
        f.text(x0 + 170, 40, title, 'l b')
    f.text(450, 342, 'After 5τ the capacitor is within 1 % of its final value; the dashed tangent at t = 0 reaches the final value exactly at t = τ', 's m')
    return f.svg('RC charging and discharging curves with the time constant marked')


# ------------------------------------------------------------------ 2. mass-spring-damper vs series RLC
def _zig(f, x1, x2, y, n=7, amp=10):
    pts = [(x1, y)]
    step = (x2 - x1) / (n + 1)
    for i in range(1, n + 1):
        pts.append((x1 + i * step, y + (amp if i % 2 else -amp)))
    pts.append((x2, y))
    f.wire(*pts)


def mass_spring():
    f = Fig(900, 440)
    # mechanical side
    f.rect(30, 80, 12, 180, 'bx', 2)
    for k in range(9):
        f.line(30, 90 + k * 20, 18, 102 + k * 20, 'sm')
    f.line(42, 270, 380, 270, 'sm')
    _zig(f, 42, 170, 120, 7, 12); f.text(106, 96, 'spring k', 's b tg')
    f.wire((42, 200), (100, 200)); f.rect(100, 184, 40, 32, 'bx', 2); f.wire((140, 200), (180, 200))
    f.rect(158, 184, 6, 32, 'fm sm', 1)
    f.wire((140, 192), (160, 192)); f.wire((140, 208), (160, 208))
    f.text(120, 238, 'damper c', 's b tp')
    f.wire((170, 120), (180, 120), (180, 200)); f.wire((180, 120), (190, 120))
    f.rect(190, 90, 100, 140, 'bxg', 8); f.text(240, 154, 'mass m', 'l b ty'); f.text(240, 176, 'position x', 's m')
    f.arrow(300, 160, 360, 160, 'sv', 'fv', 9); f.text(330, 148, 'velocity', 's b tv')
    f.text(200, 304, 'Pull the mass and let go', 'l b'); f.text(200, 324, 'it oscillates, and the damper drains the energy', 's m')
    # arrow
    f.text(440, 180, '↔', 'xl b ty')
    # electrical side
    yt, yb = 110, 240
    f.comp('C', 520, yb, 520, yt, 'C', '', pos='left')
    f.wire((520, yt), (570, yt))
    f.comp('R', 570, yt, 680, yt, 'R', '', pos='top')
    f.comp('L', 680, yt, 790, yt, 'L', '', pos='top')
    f.wire((790, yt), (820, yt), (820, yb), (520, yb))
    f.arrow(600, yb - 24, 700, yb - 24, 'si', 'fi', 9); f.text(650, yb - 34, 'current i', 's b ti')
    f.text(670, 304, 'Charge the capacitor and close the loop', 'l b'); f.text(670, 324, 'the charge sloshes between C and L, R drains the energy', 's m')
    # mapping table
    f.rect(120, 350, 660, 74, 'bx', 8)
    f.text(450, 372, 'mass m ↔ inductance L   |   damper c ↔ resistance R', 'l b')
    f.text(450, 394, 'spring k ↔ 1 / C   |   position x ↔ charge q   |   velocity ↔ current i', 'l')
    f.text(450, 414, 'stored energy:  ½kx²  ↔  ½Cv²   and   ½mv²  ↔  ½Li²', 's m')
    return f.svg('A mass-spring-damper system and a series RLC circuit obey the same equation')


# ------------------------------------------------------------------ 3. the three damping responses
def damping_curves():
    f = Fig(900, 420)
    ax = Axes(f, 70, 30, 640, 290, 0, 14, -0.8, 1.1)
    ax.frame(grid_x=[2, 4, 6, 8, 10, 12], grid_y=[-0.5, 0.5, 1.0], xlabel='ω₀t', ylabel='v / V₀')
    ax.xticks([(2, '2'), (4, '4'), (6, '6'), (8, '8'), (10, '10'), (12, '12')], y_off=18)
    ax.yticks([(-0.5, '−0.5'), (0.5, '0.5'), (1, '1')])
    z = 0.2; wd = math.sqrt(1 - z * z)
    under = lambda t: math.exp(-z * t) * (math.cos(wd * t) + z / wd * math.sin(wd * t))
    crit = lambda t: math.exp(-t) * (1 + t)
    z2 = 2.0; s1 = -(z2 - math.sqrt(z2 * z2 - 1)); s2 = -(z2 + math.sqrt(z2 * z2 - 1))
    over = lambda t: (-s2 * math.exp(s1 * t) + s1 * math.exp(s2 * t)) / (s1 - s2)
    ax.curve(lambda t: math.exp(-z * t), 'sm dash', n=100, x0=0.0)
    ax.curve(lambda t: -math.exp(-z * t), 'sm dash', n=100, x0=1.4)
    ax.curve(under, 'sv', n=400)
    ax.curve(crit, 'sg', n=200)
    ax.curve(over, 'si', n=200)
    ax.label(5.0, 0.95, 'Underdamped  (ζ = 0.2): rings, decays inside an envelope', 's b tv', 'start', 0, 0)
    ax.label(3.2, 0.58, 'Critically damped (ζ = 1)', 's b tg', 'start', 0, 0)
    ax.label(8.3, 0.30, 'Overdamped (ζ = 2): slow, no overshoot', 's b ti', 'start', 0, 0)
    f.rect(70, 340, 740, 66, 'bx', 8)
    f.text(440, 364, 'ζ = α / ω₀ = R / (2√(L/C))   |   ζ < 1 under   |   ζ = 1 critical   |   ζ > 1 over', 'l b')
    f.text(440, 388, 'Critical damping is the fastest return to rest WITHOUT overshooting', 's m')
    return f.svg('Capacitor voltage after a switch is closed for underdamped, critically damped and overdamped series RLC circuits')


# ------------------------------------------------------------------ 4. roots of the characteristic equation
def root_locus():
    f = Fig(900, 400)
    ox, oy, u = 470, 210, 90        # origin px, scale px per unit (ω0 = 1)
    X = lambda s: ox + s * u
    Y = lambda w: oy - w * u
    f.arrow(60, oy, 640, oy, 'ax', 'fm', 8); f.text(630, oy + 20, 'σ (real part)', 's m', 'end')
    f.arrow(ox, 380, ox, 20, 'ax', 'fm', 8); f.text(ox + 10, 30, 'jω', 's m', 'start')
    # circle arcs (underdamped region)
    f.add(f'<path d="M{X(0)} {Y(1)} A{u} {u} 0 0 0 {X(-1)} {oy} A{u} {u} 0 0 0 {X(0)} {Y(-1)}" class="sv dash"/>')
    # real branches
    f.line(X(-1), oy, X(-5.2), oy, 'si dash'); f.line(X(-1), oy, X(-0.05), oy, 'si dash')
    for w in (1, -1):
        f.add(f'<path d="M{X(0)-6} {Y(w)-6} l12 12 m0 -12 l-12 12" class="sr"/>')
    f.add(f'<path d="M{X(-0.2)-6} {Y(0.98)-6} l12 12 m0 -12 l-12 12" class="sv"/>'); f.add(f'<path d="M{X(-0.2)-6} {Y(-0.98)-6} l12 12 m0 -12 l-12 12" class="sv"/>')
    f.add(f'<path d="M{X(-1)-6} {oy-6} l12 12 m0 -12 l-12 12" class="sg"/>')
    for s in (-0.268, -3.732):
        f.add(f'<path d="M{X(s)-6} {oy-6} l12 12 m0 -12 l-12 12" class="si"/>')
    f.text(X(0) + 12, Y(1) + 4, 'R = 0 : pure oscillation at ω₀', 's b tr', 'start')
    f.text(X(-0.62), Y(0.95), 'underdamped: poles move left on a circle', 's b tv', 'end')
    f.text(X(-0.62), Y(0.95) + 16, 'of radius ω₀ as R grows', 's b tv', 'end')
    f.text(X(-1) - 14, oy + 30, 'critical: a double pole', 's b tg', 'end'); f.text(X(-1) - 14, oy + 46, 'at −α = −ω₀', 's b tg', 'end')
    f.text(X(-3.2), oy - 22, 'overdamped: two separate real poles', 's b ti', 'middle')
    f.text(X(-3.2), oy - 38, 'one goes toward 0 (slow), one far left (fast)', 's b ti', 'middle')
    f.rect(70, 280, 330, 100, 'bx', 8)
    f.text(235, 306, 'Roots of  s² + (R/L)s + 1/LC = 0', 'l b ty')
    f.text(235, 330, 's = −α ± √(α² − ω₀²)', 'l'); f.text(235, 352, 'α = R / 2L ,    ω₀ = 1 / √(LC)', 'l')
    return f.svg('How the roots of the series RLC characteristic equation move as the resistance grows')


# ------------------------------------------------------------------ 5. series resonance curves
def res_series():
    f = Fig(900, 380)
    ax = Axes(f, 60, 40, 380, 250, 0.3, 1.7, 0, 1.1)
    ax.frame(grid_x=[0.5, 1, 1.5], grid_y=[0.5, 1], xlabel='ω/ω₀', ylabel='I / I_{max}')
    ax.xticks([(0.5, '0.5'), (1, '1'), (1.5, '1.5')], y_off=18); ax.yticks([(0.5, '0.5'), (1, '1')])
    mag = lambda x, Q: 1 / math.sqrt(1 + Q * Q * (x - 1 / x) ** 2)
    ax.curve(lambda x: mag(x, 2), 'sg', x0=0.31, n=300)
    ax.curve(lambda x: mag(x, 5), 'sv', x0=0.31, n=300)
    ax.curve(lambda x: mag(x, 15), 'sp', x0=0.31, n=500)
    ax.hline(1 / math.sqrt(2), 'sm dash'); ax.label(1.72, 0.71, '0.707 (half power)', 's m', 'end', 0, -6)
    Q = 5
    x1 = math.sqrt(1 + 1 / (4 * Q * Q)) - 1 / (2 * Q); x2 = x1 + 1 / Q
    f.line(ax.X(x1), ax.Y(0.707), ax.X(x1), ax.Y(0), 'sm dash'); f.line(ax.X(x2), ax.Y(0.707), ax.X(x2), ax.Y(0), 'sm dash')
    f.arrow(ax.X(x1), ax.Y(0.2), ax.X(x2), ax.Y(0.2), 'sy', 'fy', 7); f.arrow(ax.X(x2), ax.Y(0.2), ax.X(x1), ax.Y(0.2), 'sy', 'fy', 7)
    f.text(ax.X(1), ax.Y(0.2) - 8, 'bandwidth', 's b ty')
    ax.label(1.0, 1.0, 'Q = 15', 's b tp', 'start', 6, -4)
    ax.label(1.14, 0.9, 'Q = 5', 's b tv', 'start', 0, 0)
    ax.label(1.28, 0.46, 'Q = 2', 's b tg', 'start', 0, 0)
    # phase
    ax2 = Axes(f, 500, 40, 380, 250, 0.3, 1.7, -95, 95)
    ax2.frame(grid_x=[0.5, 1, 1.5], grid_y=[-90, -45, 45, 90], xlabel='ω/ω₀', ylabel='φ  (V leads I)')
    ax2.xticks([(0.5, '0.5'), (1, '1'), (1.5, '1.5')], y_off=-6); ax2.yticks([(-90, '−90°'), (-45, '−45°'), (45, '45°'), (90, '90°')])
    ph = lambda x, Q: math.degrees(math.atan(Q * (x - 1 / x)))
    ax2.curve(lambda x: ph(x, 2), 'sg', x0=0.31, n=200); ax2.curve(lambda x: ph(x, 5), 'sv', x0=0.31, n=200); ax2.curve(lambda x: ph(x, 15), 'sp', x0=0.31, n=300)
    ax2.label(0.34, 70, 'capacitive:', 's b tg', 'start'); ax2.label(0.34, 55, 'current leads', 's m', 'start')
    ax2.label(1.68, -55, 'inductive:', 's b tg', 'end'); ax2.label(1.68, -70, 'current lags', 's m', 'end')
    f.text(450, 350, 'High Q  ⇒  sharp, narrow peak.     Bandwidth = ω₀ / Q = R / L', 'l b')
    f.text(450, 370, 'Half-power points ω₁, ω₂ are where |I| = 0.707 I_{max} and the phase is ±45°', 's m')
    return f.svg('Current magnitude and phase of a series RLC circuit against frequency for three values of Q')


# ------------------------------------------------------------------ 6. series phasors below / at / above resonance
def res_phasors():
    f = Fig(900, 470)
    Q = 2.5
    cases = [(0.65, 'Below resonance  ω < ω₀', 'X_C > X_L :  capacitive'), (1.0, 'At resonance  ω = ω₀', 'X_L = X_C :  purely resistive'), (1.45, 'Above resonance  ω > ω₀', 'X_L > X_C :  inductive')]
    u = 40
    for k, (x, title, sub) in enumerate(cases):
        ox, oy = 90 + k * 300, 240
        f.text(ox + 80, 36, title, 'l b'); f.text(ox + 80, 56, sub, 's m')
        f.arrow(ox - 40, oy, ox + 170, oy, 'ax', 'fm', 8); f.text(ox + 170, oy + 16, 'I', 's b ti', 'end')
        f.arrow(ox, oy + 190, ox, 80, 'ax', 'fm', 8)
        VR = 1.0; VL = Q * x; VC = Q / x
        f.arrow(ox, oy, ox + VR * 80, oy, 'sy', 'fy', 9)
        f.text(ox + VR * 80 + 4, oy + 16, 'V_R', 's b ty', 'start')
        f.arrow(ox, oy, ox, oy - VL * u, 'sv', 'fv', 9); f.text(ox + 8, oy - VL * u - 4, 'V_L', 's b tv', 'start')
        f.arrow(ox, oy, ox, oy + VC * u, 'si', 'fi', 9); f.text(ox + 8, oy + VC * u + 14, 'V_C', 's b ti', 'start')
        net = VL - VC
        f.line(ox + VR * 80, oy, ox + VR * 80, oy - net * u, 'sm dash')
        f.arrow(ox, oy, ox + VR * 80, oy - net * u, 'sp', 'fp', 9)
        f.text(ox + VR * 80 + 8, oy - net * u - 6, 'V (supply)', 's b tp', 'start')
    f.text(450, 458, 'At resonance V_L and V_C cancel exactly, so the supply sees only R. Each is Q times the supply voltage', 'l b')
    return f.svg('Phasor diagrams of a series RLC circuit below, at and above resonance')


# ------------------------------------------------------------------ 7. parallel resonance
def res_parallel():
    f = Fig(900, 380)
    yt, yb = 70, 250
    f.comp('I', 40, yb, 40, yt, 'I_s', '', pos='left')
    f.wire((40, yt), (270, yt)); f.wire((40, yb), (270, yb))
    for x, kind, lab in ((110, 'R', 'R'), (190, 'L', 'L'), (270, 'C', 'C')):
        f.dot(x, yt); f.dot(x, yb)
        f.wire((x, yt), (x, yt + 30)); f.wire((x, yb - 30), (x, yb))
        f.comp(kind, x, yt + 30, x, yb - 30, lab, '', pos='right')
    f.wire((270, yt), (290, yt)); f.wire((270, yb), (290, yb))
    f.text(170, 296, 'Parallel RLC fed by a current source', 'l b')
    f.text(170, 318, 'Admittance Y = 1/R + j(ωC − 1/ωL)', 's m')
    ax = Axes(f, 400, 40, 440, 250, 0.3, 1.7, 0, 1.1)
    ax.frame(grid_x=[0.5, 1, 1.5], grid_y=[0.5, 1], xlabel='ω/ω₀', ylabel='|Z| / R')
    ax.xticks([(0.5, '0.5'), (1, '1'), (1.5, '1.5')], y_off=18); ax.yticks([(0.5, '0.5'), (1, '1')])
    mag = lambda x, Q: 1 / math.sqrt(1 + Q * Q * (x - 1 / x) ** 2)
    ax.curve(lambda x: mag(x, 3), 'sg', x0=0.31, n=300); ax.curve(lambda x: mag(x, 10), 'sp', x0=0.31, n=500)
    ax.label(1.0, 1.0, '|Z| = R at ω₀ (maximum)', 's b ty', 'start', 10, -6)
    ax.label(1.68, 0.92, 'Q = 10 (sharper)', 's b tp', 'end'); ax.label(1.68, 0.78, 'Q = 3', 's b tg', 'end')
    f.text(620, 330, 'Below ω₀ the inductor wins: the circuit looks inductive.', 's m')
    f.text(620, 348, 'Above ω₀ the capacitor wins: capacitive. At ω₀ the two branch currents cancel.', 's m')
    f.text(620, 370, 'I_L = I_C = Q·I_s  circulating inside', 's b ty')
    return f.svg('Parallel RLC circuit and its impedance against frequency')


FIGS = {
    'l6_rc_curves': rc_curves,
    'l6_mass_spring': mass_spring,
    'l6_damping_curves': damping_curves,
    'l6_root_locus': root_locus,
    'l6_res_series': res_series,
    'l6_res_phasors': res_phasors,
    'l6_res_parallel': res_parallel,
}
