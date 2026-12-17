import math
from svglib import Fig, Axes, Phasors, text

BG_CORE = '<path d="M{x0} {y0} H{x1} V{y1} H{x0}Z M{a0} {b0} V{b1} H{a1} V{b0}Z" fill-rule="evenodd" class="fs3 sm"/>'


def _core(f, x0, y0, x1, y1, t):
    f.add(BG_CORE.format(x0=x0, y0=y0, x1=x1, y1=y1, a0=x0 + t, b0=y0 + t, a1=x1 - t, b1=y1 - t))


def _winding(f, xc, ya, yb, n, cls, half=24):
    """n slanted turns wound around a vertical core leg centred at xc"""
    step = (yb - ya) / n
    for k in range(n):
        y = ya + k * step
        f.line(xc - half, y, xc + half, y + step * 0.55, cls)


# ------------------------------------------------------------------ 1. physical transformer
def mutual():
    f = Fig(900, 380)
    x0, y0, x1, y1, t = 300, 80, 600, 300, 40
    _core(f, x0, y0, x1, y1, t)
    f.text(450, 68, 'Laminated iron core', 's m')
    xl, xr = x0 + t / 2, x1 - t / 2
    _winding(f, xl, 120, 260, 7, 'sv')
    _winding(f, xr, 120, 260, 4, 'si')
    # flux loop
    fx0, fy0, fx1, fy1 = 345, 125, 555, 255
    f.wire((fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1), (fx0, fy0 + 12), cls='sy')
    f.arrow(fx0, fy0 + 30, fx0, fy0 + 12, 'sy', 'fy', 10)
    f.text(450, 195, 'Φ (flux)', 'l b ty')
    f.text(450, 215, 'links both coils', 's m')
    # primary side
    f.comp('AC', 170, 300, 170, 110, 'V_p', '', pos='left')
    f.wire((170, 110), (276, 110), (xl - 24, 122)); f.wire((170, 300), (276, 300), (xl + 24, 262))
    f.text(150, 336, 'Primary', 'l b tv', 'middle'); f.text(150, 356, 'N_p turns', 's m')
    f.arrow(200, 98, 250, 98, 'sv', 'fv', 9); f.text(226, 88, 'I_p', 's b tv')
    # secondary side
    f.comp('Z', 730, 110, 730, 300, 'Z_L', '', pos='right')
    f.wire((xr + 24, 122), (630, 110), (730, 110)); f.wire((xr - 24, 262), (630, 300), (730, 300))
    f.text(750, 336, 'Secondary', 'l b ti', 'middle'); f.text(750, 356, 'N_s turns', 's m')
    f.arrow(645, 98, 695, 98, 'si', 'fi', 9); f.text(670, 88, 'I_s', 's b ti')
    f.text(450, 345, 'Changing flux Φ induces a voltage in EVERY turn it threads', 'l b')
    return f.svg('Two coils wound on one iron core share the same alternating flux')


# ------------------------------------------------------------------ 2. ideal transformer symbol and rules
def ideal():
    f = Fig(900, 420)
    yt, yb = 90, 230
    f.comp('AC', 140, yb, 140, yt, 'V_p', '', pos='left')
    f.wire((140, yt), (380, yt)); f.wire((140, yb), (380, yb))
    f.transformer(380, 480, yt, yb)
    f.wire((480, yt), (720, yt)); f.wire((480, yb), (720, yb))
    f.comp('Z', 720, yt, 720, yb, 'Z_L', '', pos='right')
    f.dot(358, yt + 4, 4.5, 'fy'); f.dot(502, yt + 4, 4.5, 'fy')
    f.text(358, yt - 14, 'dot', 's b ty'); f.text(502, yt - 14, 'dot', 's b ty')
    f.arrow(210, yt - 12, 280, yt - 12, 'sv', 'fv', 9); f.text(246, yt - 22, 'I_p', 's b tv')
    f.arrow(570, yt - 12, 640, yt - 12, 'si', 'fi', 9); f.text(606, yt - 22, 'I_s', 's b ti')
    f.text(430, yb + 26, 'N_p : N_s', 'l b ty'); f.text(430, yb + 46, 'a = N_p / N_s', 's m')
    f.text(262, yb + 30, 'primary side', 's m'); f.text(598, yb + 30, 'secondary side', 's m')
    f.rect(120, 290, 660, 108, 'bxg', 10)
    f.text(450, 322, 'V_s / V_p = N_s / N_p = 1 / a      |      I_s / I_p = N_p / N_s = a', 'l b')
    f.text(450, 350, 'S_{in} = V_p I_p  =  V_s I_s = S_{out}        (no losses: power in = power out)', 'l')
    f.text(450, 376, 'Z_{in} = V_p / I_p  =  a² · Z_L        (the load as seen from the source)', 'l')
    return f.svg('Ideal transformer circuit symbol with the dot convention and the turns-ratio rules')


# ------------------------------------------------------------------ 3. reflected impedance
def reflect():
    f = Fig(900, 360)
    yt, yb = 80, 220
    # left: transformer with load
    f.comp('AC', 50, yb, 50, yt, 'V_p', '', pos='left')
    f.wire((50, yt), (170, yt)); f.wire((50, yb), (170, yb))
    f.transformer(170, 250, yt, yb)
    f.wire((250, yt), (340, yt)); f.wire((250, yb), (340, yb))
    f.comp('Z', 340, yt, 340, yb, 'Z_L', '', pos='right')
    f.text(195, 268, 'N_p : N_s', 's b ty'); f.text(200, 310, 'Real circuit', 'l b')
    f.text(200, 332, 'load on the secondary', 's m')
    f.text(470, 160, '≡', 'xl b ty')
    # right: equivalent
    f.comp('AC', 560, yb, 560, yt, 'V_p', '', pos='left')
    f.wire((560, yt), (690, yt)); f.wire((560, yb), (690, yb))
    f.comp('Z', 690, yt, 690, yb, "Z_{in} = a²Z_L", '', pos='right')
    f.text(650, 310, 'What the source feels', 'l b'); f.text(650, 332, 'no transformer needed', 's m')
    f.text(450, 40, 'Z_{in} = a² Z_L ,   a = N_p / N_s', 'l b ty')
    return f.svg('A load on the secondary appears as a² times larger impedance on the primary')


# ------------------------------------------------------------------ 4. practical transformer equivalent circuit
def _equiv_base(f, ox, ref):
    yt, yb = 100, 240
    f.text(ox + 40, yt - 40, 'V_1', 'l b tv', 'middle')
    f.wire((ox + 10, yt), (ox + 70, yt))
    f.wire((ox + 10, yb), (ox + 600, yb))
    f.terminal(ox + 10, yt, '', 'left'); f.terminal(ox + 10, yb, '', 'left')
    f.comp('R', ox + 70, yt, ox + 150, yt, 'R_p' if not ref else 'R_e', '', pos='top')
    f.comp('L', ox + 150, yt, ox + 240, yt, 'X_p' if not ref else 'X_e', '', pos='top')
    return yt, yb


def equiv_full():
    f = Fig(900, 370)
    ox = 10
    yt, yb = _equiv_base(f, ox, False)
    # shunt branch
    f.wire((ox + 240, yt), (ox + 300, yt))
    f.dot(ox + 270, yt)
    f.wire((ox + 270, yt), (ox + 270, yt + 20))
    f.wire((ox + 270, yt + 20), (ox + 235, yt + 20), (ox + 235, yt + 30)); f.wire((ox + 270, yt + 20), (ox + 305, yt + 20), (ox + 305, yt + 30))
    f.comp('R', ox + 235, yt + 30, ox + 235, yb - 20, 'R_c', '', pos='left')
    f.comp('L', ox + 305, yt + 30, ox + 305, yb - 20, 'X_m', '', pos='right')
    f.wire((ox + 235, yb - 20), (ox + 235, yb)); f.wire((ox + 305, yb - 20), (ox + 305, yb))
    f.dot(ox + 235, yb); f.dot(ox + 305, yb)
    f.text(ox + 270, yb + 30, 'core loss', 's b tp'); f.text(ox + 270, yb + 46, 'magnetising', 's b tg')
    # ideal transformer
    f.wire((ox + 300, yt), (ox + 360, yt))
    f.transformer(ox + 360, ox + 440, yt, yb)
    f.text(ox + 400, yb + 30, 'ideal  N_p : N_s', 's b ty')
    f.wire((ox + 440, yt), (ox + 480, yt))
    f.comp('R', ox + 480, yt, ox + 560, yt, 'R_s', '', pos='top')
    f.comp('L', ox + 560, yt, ox + 650, yt, 'X_s', '', pos='top')
    f.wire((ox + 650, yt), (ox + 700, yt)); f.wire((ox + 440, yb), (ox + 700, yb))
    f.comp('Z', ox + 700, yt, ox + 700, yb, 'Z_L', '', pos='right')
    f.text(ox + 110, yb + 66, 'winding resistance and leakage reactance', 's m')
    f.text(ox + 620, yb + 66, 'of each winding (R in series with X)', 's m')
    f.text(450, 352, 'Everything that is "not ideal" is added as a separate element around the ideal transformer', 'l b')
    return f.svg('Equivalent circuit of a practical transformer')


def equiv_ref():
    f = Fig(900, 340)
    ox = 10
    yt, yb = 100, 240
    f.text(ox + 40, yt - 40, 'V_1', 'l b tv', 'middle')
    f.wire((ox + 10, yt), (ox + 70, yt)); f.wire((ox + 10, yb), (ox + 520, yb))
    f.terminal(ox + 10, yt, '', 'left'); f.terminal(ox + 10, yb, '', 'left')
    f.wire((ox + 70, yt), (ox + 130, yt)); f.dot(ox + 100, yt)
    f.wire((ox + 100, yt), (ox + 100, yt + 20))
    f.wire((ox + 100, yt + 20), (ox + 65, yt + 20), (ox + 65, yt + 30)); f.wire((ox + 100, yt + 20), (ox + 135, yt + 20), (ox + 135, yt + 30))
    f.comp('R', ox + 65, yt + 30, ox + 65, yb - 20, 'R_c', '', pos='left')
    f.comp('L', ox + 135, yt + 30, ox + 135, yb - 20, 'X_m', '', pos='right')
    f.wire((ox + 65, yb - 20), (ox + 65, yb)); f.wire((ox + 135, yb - 20), (ox + 135, yb)); f.dot(ox + 65, yb); f.dot(ox + 135, yb)
    f.wire((ox + 100, yt), (ox + 190, yt))
    f.comp('R', ox + 190, yt, ox + 300, yt, 'R_e = R_p + a²R_s', '', pos='top')
    f.comp('L', ox + 300, yt, ox + 430, yt, 'X_e = X_p + a²X_s', '', pos='top')
    f.wire((ox + 430, yt), (ox + 520, yt))
    f.comp('Z', ox + 520, yt, ox + 520, yb, "a²Z_L", '', pos='right')
    f.arrow(ox + 580, yt + 20, ox + 580, yb - 20, 'sm', 'fm', 8)
    f.text(ox + 600, 160, 'V_2′ = a V_2', 's b', 'start'); f.text(ox + 600, 180, 'I_2′ = I_2 / a', 's b', 'start')
    f.text(ox + 600, 206, '(secondary quantities', 's m', 'start'); f.text(ox + 600, 222, 'referred to the primary)', 's m', 'start')
    f.text(ox + 100, yb + 30, 'no-load branch', 's b tg')
    f.text(ox + 300, yb + 30, 'series branch = the load-dependent part', 's b tp')
    f.text(450, 322, 'Simplified: ideal transformer removed; everything is on the primary side', 'l b')
    return f.svg('Equivalent circuit of a practical transformer referred to the primary')


# ------------------------------------------------------------------ 5. no-load phasors
def phasor_noload():
    f = Fig(900, 400)
    P = Phasors(f, 250, 210, 1)
    # reference: V1 horizontal. Flux and I_m lag by 90 deg, I_c in phase with V1
    f.arrow(60, 210, 450, 210, 'ax', 'fm', 8); f.arrow(250, 380, 250, 30, 'ax', 'fm', 8)
    f.arrow(250, 210, 400, 210, 'sv', 'fv', 11); f.text(412, 200, 'V₁', 'l b tv', 'start')
    f.arrow(250, 210, 250, 330, 'sg', 'fg', 11); f.text(262, 340, 'I_m, Φ', 'l b tg', 'start')
    f.text(262, 356, 'lag V₁ by 90°', 's m', 'start')
    # wrong direction: y up is minus in svg. Lagging = downward in this diagram
    f.arrow(250, 210, 330, 210, 'sp', 'fp', 11)
    f.arrow(330, 210, 330, 330, 'sg dash', 'fg', 9)
    f.arrow(250, 210, 330, 330, 'sy', 'fy', 11); f.text(346, 350, 'I₀ (no-load current)', 'l b ty', 'start')
    f.text(290, 196, 'I_c', 's b tp')
    f.text(150, 240, 'I_c: in phase with V₁', 's b tp', 'start')
    f.arc_arrow(250, 210, 52, 0, -56, 'sm', 'fm', 7)
    f.text(318, 268, 'φ₀', 's b')
    f.arrow(250, 210, 100, 210, 'sr', 'fr', 11); f.text(78, 200, 'E₁ = −V₁', 'l b tr', 'start')
    f.text(60, 150, 'E₂ ∝ −dΦ/dt', 's m', 'start')
    # right panel text
    f.rect(560, 40, 320, 320, 'bx', 10)
    f.text(720, 72, 'Reading the diagram', 'l b ty')
    lines = ['• V₁ is the reference.', '• The flux Φ must make E₁ = −V₁,', '   and E = −N dΦ/dt, so Φ lags', '   V₁ by 90°.',
             '• I_m (magnetising) makes the', '   flux, so it is in phase with Φ.', '• I_c supplies the core loss,', '   so it is in phase with V₁.',
             '• I₀ = I_c + I_m is small: only', '   2–5 % of the rated current.']
    for k, s in enumerate(lines):
        f.text(580, 104 + k * 22, s, 's', 'start')
    return f.svg('No-load phasor diagram of a practical transformer')


# ------------------------------------------------------------------ 6. on-load phasors (referred to primary)
def phasor_load():
    f = Fig(900, 420)
    # numbers: V2' = 2400 (reference). I = 10 A at -36.87 deg. R_e=4, X_e=8. Drops exaggerated for visibility.
    ox, oy = 50, 300
    V2 = 420
    phi = math.radians(36.87)
    ex = 8.0   # exaggeration: 520 px for 2400 V -> 0.2167 px/V ; drops enlarged x5
    k = V2 / 2400 * ex
    I = 10 * 60 / 6   # current arrow 100px
    dx, dy = math.cos(phi), math.sin(phi)         # lagging: points down-right in SVG
    f.arrow(ox, oy, ox + V2, oy, 'sv', 'fv', 11); f.text(ox + V2 / 2, oy + 26, "V₂′  (reference)", 'l b tv')
    # I lagging
    f.arrow(ox, oy, ox + 110 * dx, oy + 110 * dy, 'si', 'fi', 11); f.text(ox + 110 * dx + 6, oy + 110 * dy + 16, 'I  (lags by φ₂)', 'l b ti', 'start')
    f.arc_arrow(ox, oy, 60, 0, -36.87, 'sm', 'fm', 7); f.text(ox + 78, oy + 22, 'φ₂', 's b')
    # drops: I*Re along I, I*Xe at +90 deg from I (up-right in SVG)
    Re, Xe = 4, 8
    dr = 10 * Re * k; dxe = 10 * Xe * k
    sx, sy = ox + V2, oy
    f.arrow(sx, sy, sx + dr * dx, sy + dr * dy, 'sg', 'fg', 9)
    f.text(sx + dr * dx / 2 + 8, sy + dr * dy / 2 + 22, 'I R_e', 's b tg', 'start')
    px, py = sx + dr * dx, sy + dr * dy
    nx, ny = dy, -dx   # I rotated by +90 deg (math ccw) in screen coords: (dx,-dy) rotated -> (dy,-dx)... pointing up/right
    f.arrow(px, py, px + dxe * nx, py + dxe * ny, 'sp', 'fp', 9)
    f.text(px + dxe * nx + 8, py + dxe * ny + 4, 'I X_e', 's b tp', 'start')
    ex_, ey_ = px + dxe * nx, py + dxe * ny
    f.arrow(ox, oy, ex_, ey_, 'sy', 'fy', 11)
    f.text(ex_ - 20, ey_ - 14, 'V₁ = V₂′ + I(R_e + jX_e)', 'l b ty', 'middle')
    f.text(ox + 30, 40, 'Drops are drawn 8× bigger than true size so you can see them', 's m', 'start')
    f.rect(650, 110, 240, 270, 'bx', 10)
    f.text(770, 140, 'Example (numbers above)', 'l b ty')
    for j, s in enumerate(['V₂′ = 2400 V,  I = 10 A', 'cos φ₂ = 0.8 lagging', 'R_e = 4 Ω,  X_e = 8 Ω', '',
                           'V₁ = 2400 + 10∠−36.9° (4 + j8)', '   = 2480∠0.9° V', '', 'Regulation = (2480 − 2400)/2400', '   = 3.35 %']):
        f.text(662, 172 + j * 22, s, 's', 'start')
    return f.svg('Phasor diagram of a loaded transformer referred to the primary')


# ------------------------------------------------------------------ 7. core loss physics: hysteresis and eddy currents
def core_losses():
    f = Fig(900, 360)
    # left: B-H loop
    ax = Axes(f, 50, 50, 300, 250, -1.3, 1.3, -1.3, 1.3)
    ax.frame(xlabel='H', ylabel='B')
    n = 200
    pts = []
    for k in range(n + 1):
        t = 2 * math.pi * k / n
        H = math.cos(t); B = math.tanh(2.3 * math.cos(t - 0.55))
        pts.append((ax.X(H * 1.15), ax.Y(B * 1.15)))
    f.add('<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + 'Z" class="sp fillp"/>')
    f.text(200, 332, 'Hysteresis loss: the loop area, lost every cycle', 'l b')
    f.text(200, 350, 'P_h grows with f and with B_{max}', 's m')
    # right: eddy currents
    def block(x, y, w, h, strips, label):
        sw = w / strips
        for s in range(strips):
            f.rect(x + s * sw + 1, y, sw - 2, h, 'bx', 2)
        # eddy loops
        for s in range(strips):
            cx = x + s * sw + sw / 2
            rx = (sw - 8) / 2 if strips > 1 else w / 2 - 12
            ry = min(h / 2 - 12, rx * 1.7)
            f.add(f'<ellipse cx="{cx:.1f}" cy="{y + h / 2:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" class="sr fn" />')
        f.text(x + w / 2, y + h + 28, label, 's b')
    block(430, 70, 150, 190, 1, 'Solid core')
    f.text(505, 300, 'one big loop: big current', 's m')
    block(650, 70, 200, 190, 8, 'Laminated core')
    f.text(750, 300, 'many tiny loops: small current', 's m')
    f.text(640, 332, 'Eddy-current loss: P_e ∝ f² · B_{max}² · t²  (t = sheet thickness)', 'l b')
    f.text(640, 350, 'thin insulated sheets chop the loops up', 's m')
    f.text(580, 40, 'Both are CORE losses: they depend on the voltage, not on the load', 's b ty')
    return f.svg('Hysteresis loop and eddy currents in solid versus laminated cores')


# ------------------------------------------------------------------ 8. efficiency curve
def efficiency():
    f = Fig(800, 400)
    S, Pc, Pcu = 25000, 200, 300
    eta = lambda x, pf: 100 * x * S * pf / (x * S * pf + Pc + x * x * Pcu)
    ax = Axes(f, 80, 30, 640, 280, 0, 1.4, 90, 100)
    ax.frame(grid_x=[0.25, 0.5, 0.75, 1.0, 1.25], grid_y=[92, 94, 96, 98], xlabel='load / rated', ylabel='η (%)')
    ax.xticks([(0, '0'), (0.5, '0.5'), (1.0, '1.0')], y_off=18)
    ax.yticks([(92, '92'), (94, '94'), (96, '96'), (98, '98'), (100, '100')])
    ax.curve(lambda x: eta(x, 1.0), 'sg', x0=0.09)
    ax.curve(lambda x: eta(x, 0.8), 'sv', x0=0.09)
    xm = math.sqrt(Pc / Pcu)
    ax.vline(xm, 'sm dash', y0=90, y1=eta(xm, 1.0))
    ax.dot(xm, eta(xm, 1.0), 'fy', 6)
    ax.label(xm + 0.03, 91.4, 'peak where  core loss = copper loss', 's b ty', 'start')
    ax.label(xm + 0.03, 91.9 + 0.8, 'x = √(P_c / P_cu) = 0.82 of rated', 's b ty', 'start')
    ax.label(1.0, eta(1.0, 1.0) + 0.6, 'unity pf', 's b tg', 'middle')
    ax.label(1.0, eta(1.0, 0.8) - 0.7, 'pf 0.8 lagging', 's b tv', 'middle')
    f.text(400, 370, 'Example: 25 kVA, P_{core} = 200 W, P_{cu}(full load) = 300 W', 'l b')
    return f.svg('Transformer efficiency against load')


FIGS = {
    'l5_mutual': mutual,
    'l5_ideal': ideal,
    'l5_reflect': reflect,
    'l5_equiv_full': equiv_full,
    'l5_equiv_ref': equiv_ref,
    'l5_phasor_noload': phasor_noload,
    'l5_phasor_load': phasor_load,
    'l5_core_losses': core_losses,
    'l5_efficiency': efficiency,
}
