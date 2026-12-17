import math
from svglib import Fig, Axes, Phasors, text

S3 = math.sqrt(3)
rad = math.radians


def _box(ax, xticks, yticks, xlabel='', ylabel=''):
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


# ------------------------------------------------------------------ 1. generator
def generator():
    f = Fig(900, 450)
    cx, cy, R = 230, 238, 160
    f.circle(cx, cy, R, 'w')
    f.circle(cx, cy, R - 40, 'sm dash')
    coils = [(90, 'A', 'fv', 'tv'), (330, 'B', 'fi', 'ti'), (210, 'C', 'fp', 'tp')]
    for a, nm, fc, tc in coils:
        for ang, lab in ((a, nm), (a + 180, nm + '′')):
            x = cx + (R - 20) * math.cos(rad(ang)); y = cy - (R - 20) * math.sin(rad(ang))
            f.dot(x, y, 11, fc)
            lx = cx + (R + 22) * math.cos(rad(ang)); ly = cy - (R + 22) * math.sin(rad(ang))
            f.text(lx, ly + 5, lab, 'l b ' + tc)
        # coil axis
        x1 = cx + (R - 20) * math.cos(rad(a)); y1 = cy - (R - 20) * math.sin(rad(a))
        x2 = cx + (R - 20) * math.cos(rad(a + 180)); y2 = cy - (R - 20) * math.sin(rad(a + 180))
        f.line(x1, y1, x2, y2, 'sm dash')
    f.rect(cx - 55, cy - 17, 55, 34, 'bx', 0); f.rect(cx, cy - 17, 55, 34, 'bxg', 0)
    f.text(cx - 27, cy + 6, 'N', 'l b'); f.text(cx + 27, cy + 6, 'S', 'l b')
    f.arc_arrow(cx, cy, 82, 200, 340, 'sy', 'fy')
    f.text(cx + 26, cy + 98, 'ω', 'l b ty')
    f.text(cx, 20, 'Stator: three identical coils 120° apart', 's b ty')
    f.text(cx, 442, 'Rotor: a magnet turned by the shaft', 's m')
    f.rect(480, 80, 390, 300, 'bxg', 10)
    f.text(675, 112, 'One spin, three voltages', 'l b ty')
    rows = [('e_A = E_m sin ωt', 'tv'), ('e_B = E_m sin(ωt − 120°)', 'ti'), ('e_C = E_m sin(ωt − 240°) = E_m sin(ωt + 120°)', 'tp')]
    for i, (t, c) in enumerate(rows):
        f.text(675, 152 + 30 * i, t, 'l b ' + c)
    f.text(675, 260, 'Same size and frequency, each 120° behind the last.', 's')
    f.text(675, 290, 'At every instant   e_A + e_B + e_C = 0', 's b ty')
    f.text(675, 330, 'Frequency:  f = P n / 120   (P poles, n in rpm)', 's')
    f.text(675, 354, 'e.g. 4 poles at 1500 rpm gives 50 Hz', 's m')
    return f.svg('Schematic three-phase generator: a rotating magnet inside three coils placed 120 degrees apart')


# ------------------------------------------------------------------ 2. waves + phasors
def waves():
    f = Fig(900, 400)
    ax = Axes(f, 60, 50, 480, 250, 0, 450, -1.35, 1.35)
    _box(ax, [(v, f'{v}°') for v in range(0, 451, 90)], [(-1, '−1'), (0, '0'), (1, '1')], 'ωt', 'e / E_m')
    ax.curve(lambda x: math.sin(rad(x)), 'sv', n=300)
    ax.curve(lambda x: math.sin(rad(x - 120)), 'si', n=300)
    ax.curve(lambda x: math.sin(rad(x + 120)), 'sp', n=300)
    ax.hline(0, 'sy dash')
    f.text(ax.X(40), ax.Y(1.18), 'e_A', 's b tv'); f.text(ax.X(160), ax.Y(1.18), 'e_B', 's b ti'); f.text(ax.X(280), ax.Y(1.18), 'e_C', 's b tp')
    f.text(300, 372, 'Sum of the three curves is the gold line: zero at every instant', 's b ty')
    ph = Phasors(f, 725, 175, 105)
    ph.circle(1)
    ph.axes((-1.3, 1.3), (-1.3, 1.3))
    ph.polar(1, 0, 'E_{AN}', cls='sv', fcls='fv', tcls='tv', ldx=8, ldy=-4)
    ph.polar(1, -120, 'E_{BN}', cls='si', fcls='fi', tcls='ti', ldx=8, ldy=14)
    ph.polar(1, 120, 'E_{CN}', cls='sp', fcls='fp', tcls='tp', ldx=8, ldy=-6)
    ph.angle(0.35, -120, 0, '120°', ldx=-4, ldy=10)
    f.text(725, 345, 'Phasors: equal length, 120° apart', 's m')
    return f.svg('Three sinusoidal phase voltages 120 degrees apart whose sum is zero, with their phasors')


# ------------------------------------------------------------------ 3. power: constant vs pulsating
def power_wave():
    f = Fig(900, 400)
    phi = math.acos(0.8)
    p1 = lambda x, sh=0: math.cos(phi) - math.cos(rad(2 * (x - sh)) - phi)
    for x0, title in ((60, 'Single phase'), (500, 'Three phase')):
        f.text(x0 + 170, 28, title, 'l b ty')
    a1 = Axes(f, 60, 50, 340, 250, 0, 360, -0.6, 2.9)
    _box(a1, [(v, f'{v}°') for v in (0, 90, 180, 270, 360)], [(0, '0'), (1, '1'), (2, '2')], 'ωt', 'p / VI')
    a1.curve(lambda x: p1(x), 'sp', n=300)
    a1.hline(0.8, 'sy dash')
    a1.label(190, 0.8, 'average = 0.8', 's b ty', 'middle', 0, 18)
    f.text(230, 350, 'Power pulses at twice the line frequency', 's b')
    f.text(230, 370, 'and even dips below zero', 's m')
    a2 = Axes(f, 500, 50, 340, 250, 0, 360, -0.6, 2.9)
    _box(a2, [(v, f'{v}°') for v in (0, 90, 180, 270, 360)], [(0, '0'), (1, '1'), (2, '2'), (2.4, '2.4')], 'ωt', 'p / VI')
    a2.curve(lambda x: p1(x, 0), 'sv', n=300); a2.curve(lambda x: p1(x, 120), 'si', n=300); a2.curve(lambda x: p1(x, 240), 'sm', n=300)
    a2.hline(2.4, 'sy')
    a2.label(180, 2.4, 'total = 3 VI cos φ = 2.4', 's b ty', 'middle', 0, -10)
    f.text(670, 350, 'Three pulsating powers add to a perfectly steady one', 's b')
    f.text(670, 370, '(smooth torque: motors do not shake)', 's m')
    f.text(450, 392, 'Drawn for each phase at pf 0.8 lagging (φ = 36.87°) and VI = 1', 's m') if False else None
    return f.svg('Instantaneous power in a single-phase circuit pulsates, while the total of three phases is constant')


# ------------------------------------------------------------------ 4. phase sequence
def sequence():
    f = Fig(900, 400)
    for ox, title, b_ang, c_ang, note in ((230, 'Sequence ABC', -120, 120, 'A, B, C cross the fixed point P in that order'),
                                          (670, 'Sequence ACB', 120, -120, 'A, C, B cross the fixed point P in that order')):
        ph = Phasors(f, ox, 195, 120)
        ph.circle(1)
        ph.axes((-1.25, 1.25), (-1.25, 1.25), lab=False)
        ph.polar(1, 0, 'A', cls='sv', fcls='fv', tcls='tv', ldx=10, ldy=-4)
        ph.polar(1, b_ang, 'B', cls='si', fcls='fi', tcls='ti', ldx=8 if b_ang > 0 else 8, ldy=-6 if b_ang > 0 else 16)
        ph.polar(1, c_ang, 'C', cls='sp', fcls='fp', tcls='tp', ldx=8, ldy=-6 if c_ang > 0 else 16)
        px = ox + 150 * math.cos(rad(45)); py = 195 - 150 * math.sin(rad(45))
        f.dot(px, py, 6, 'fy'); f.text(px + 12, py - 6, 'P', 'l b ty', 'start')
        f.arc_arrow(ox, 195, 150, 10, 80, 'sy', 'fy')
        f.text(ox, 30, title, 'l b ty')
        f.text(ox, 372, note, 's m')
    f.text(450, 396, 'Phasors turn counter-clockwise. Swapping any two lines reverses the sequence (and reverses a motor).', 's b ty')
    return f.svg('Phase sequence ABC and ACB shown as counter-clockwise rotating phasors')


# ------------------------------------------------------------------ 5. Y connection
def y_connection():
    f = Fig(900, 500)
    ys = {'A': 90, 'B': 220, 'C': 350}
    xN, xn = 60, 790
    f.wire((xN, 90), (xN, 350)); f.dot(xN, 220, 4.5, 'fw')
    f.wire((xn, 90), (xn, 350)); f.dot(xn, 220, 4.5, 'fw')
    f.text(xN - 14, 224, 'N', 'l b', 'end'); f.text(xn + 14, 224, 'n', 'l b', 'start')
    cols = {'A': ('tv', 'sv', 'fv'), 'B': ('ti', 'si', 'fi'), 'C': ('tp', 'sp', 'fp')}
    for k, y in ys.items():
        f.comp('AC', xN, y, 210, y, '', '')
        f.text(135, y - 28, 'E_' + k + 'N', 's b ' + cols[k][0])
        f.wire((210, y), (560, y))
        f.text(250, y - 10, 'line ' + k, 's b ' + cols[k][0], 'start')
        f.comp('Z', 560, y, 730, y, 'Z_φ', '', pos='top')
        f.wire((730, y), (xn, y))
    f.line(xN, 440, xn, 440, 'sm dash'); f.line(xN, 350, xN, 440, 'sm dash'); f.line(xn, 350, xn, 440, 'sm dash')
    f.text(425, 462, 'neutral wire (4-wire system: carries nothing if the load is balanced)', 's m')
    # line voltage arrow between lines A and B
    f.arrow(420, 98, 420, 212, 'sy', 'fy', 9); f.arrow(420, 212, 420, 98, 'sy', 'fy', 9)
    f.text(432, 160, 'V_L = V_{AB}', 's b ty', 'start')
    f.arrow(300, 76, 380, 76, 'si', 'fi', 8); f.text(340, 66, 'I_L', 's b ti')
    f.text(135, 395, 'phase voltage', 's b'); f.text(135, 413, 'V_φ = E_{AN}', 's m')
    f.text(645, 395, 'each load carries the line current', 's m')
    f.text(645, 413, 'I_φ = I_L', 's b ti')
    return f.svg('Y-connected generator feeding a Y-connected load with a neutral wire')


# ------------------------------------------------------------------ 6. line voltage = sqrt(3) x phase voltage
def line_phase():
    f = Fig(900, 440)
    f.text(240, 30, 'V_{AB} = V_{AN} − V_{BN}', 'l b ty')
    ph = Phasors(f, 140, 250, 100)
    ph.axes((-0.4, 1.9), (-1.2, 1.2), lab=False)
    ph.polar(1, 0, 'V_{AN}', cls='sv', fcls='fv', tcls='tv', ldx=-2, ldy=18, anchor='middle')
    ph.polar(1, -120, 'V_{BN}', cls='si', fcls='fi', tcls='ti', ldx=10, ldy=14)
    ph.polar(1, 60, '−V_{BN}', cls='si', fcls='fi', tcls='ti', ldx=-8, ldy=-6, anchor='end', dashed=True)
    ph.polar(S3, 30, 'V_{AB}', cls='sy', fcls='fy', tcls='ty', ldx=8, ldy=-2)
    ph.dash(1, 0, S3 * math.cos(rad(30)), S3 * math.sin(rad(30)))
    ph.dash(math.cos(rad(60)), math.sin(rad(60)), S3 * math.cos(rad(30)), S3 * math.sin(rad(30)))
    ph.angle(0.9, 0, 30, '30°', cls='sy thin', tcls='s b ty', ldx=6, ldy=2)
    f.text(240, 408, 'Parallelogram of two phasors 60° apart: |V_{AB}| = 2 V_φ cos 30° = √3 V_φ', 's m')
    # right: triangle
    f.text(660, 30, 'All three line voltages', 'l b ty')
    ph2 = Phasors(f, 660, 235, 105)
    A = (1, 0); B = (math.cos(rad(-120)), math.sin(rad(-120))); C = (math.cos(rad(120)), math.sin(rad(120)))
    ph2.vec(*A, 'A', 'sv', 'fv', 'tv', ldx=12, ldy=4)
    ph2.vec(*B, 'B', 'si', 'fi', 'ti', ldx=-10, ldy=16, anchor='end')
    ph2.vec(*C, 'C', 'sp', 'fp', 'tp', ldx=-10, ldy=-6, anchor='end')
    ph2.vec(A[0] - B[0], A[1] - B[1], '', 'sy', 'fy', 'ty', start=B)
    ph2.vec(B[0] - C[0], B[1] - C[1], '', 'sg', 'fg', 'tg', start=C)
    ph2.vec(C[0] - A[0], C[1] - A[1], '', 'sr', 'fr', 'tr', start=A)
    for (p, q, lab, tc, dx, dy, an) in ((B, A, 'V_{AB}', 'ty', 14, 22, 'start'), (C, B, 'V_{BC}', 'tg', -10, 4, 'end'), (A, C, 'V_{CA}', 'tr', 14, -8, 'start')):
        mx, my = ph2.P((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        f.text(mx + dx, my + dy, lab, 's b ' + tc, an)
    f.text(660, 408, 'Closed equilateral triangle: V_{AB} + V_{BC} + V_{CA} = 0', 's m')
    f.text(660, 428, 'Each side is √3 × the phase voltage and leads the nearest phase voltage by 30°', 's m')
    return f.svg('Phasor derivation that the line voltage of a Y connection is root three times the phase voltage')


# ------------------------------------------------------------------ 7. delta connection
def delta():
    f = Fig(900, 470)
    a = (280, 110); b = (130, 350); c = (430, 350)
    f.wire((a[0], 40), a); f.wire(b, (50, b[1])); f.wire(c, (510, c[1]))
    f.dot(*a, 4.5, 'fw'); f.dot(*b, 4.5, 'fw'); f.dot(*c, 4.5, 'fw')
    f.comp('Z', b[0], b[1], a[0], a[1], 'Z_φ', '', pos='left')
    f.comp('Z', a[0], a[1], c[0], c[1], 'Z_φ', '', pos='right')
    f.comp('Z', b[0], b[1], c[0], c[1], 'Z_φ', '', pos='bottom')
    f.text(a[0] + 12, 52, 'line A', 's b tv', 'start'); f.text(70, b[1] - 12, 'line B', 's b ti', 'start'); f.text(490, c[1] - 12, 'line C', 's b tp', 'end')
    f.arrow(a[0] - 40, 60, a[0] - 40, 95, 'sv', 'fv', 8); f.text(a[0] - 50, 82, 'I_A', 's b tv', 'end')
    f.arrow(70, b[1] + 22, 105, b[1] + 22, 'si', 'fi', 8); f.text(86, b[1] + 40, 'I_B', 's b ti')
    f.arrow(c[0] + 25, c[1] + 22, c[0] + 60, c[1] + 22, 'sp', 'fp', 8); f.text(c[0] + 44, c[1] + 40, 'I_C', 's b tp')
    f.text(180, 205, 'I_{CA}'.replace('CA', 'BA'), 's b') if False else None
    f.text(270, 435, 'Each load sees the full line voltage:  V_φ = V_L', 's b ty')
    f.text(270, 455, 'Line current = √3 × phase current, lagging the nearest phase current by 30°', 's m')
    ph = Phasors(f, 700, 260, 100)
    f.text(700, 30, 'I_A = I_{AB} − I_{CA}', 'l b ty')
    ph.axes((-0.4, 1.9), (-1.2, 1.2), lab=False)
    ph.polar(1, 0, 'I_{AB}', cls='sv', fcls='fv', tcls='tv', ldx=-30, ldy=-10, anchor='middle')
    ph.polar(1, 120, 'I_{CA}', cls='sp', fcls='fp', tcls='tp', ldx=-8, ldy=-6, anchor='end')
    ph.polar(1, -60, '−I_{CA}', cls='sp', fcls='fp', tcls='tp', ldx=8, ldy=14, dashed=True)
    ph.polar(S3, -30, 'I_A', cls='sy', fcls='fy', tcls='ty', ldx=8, ldy=14)
    ph.dash(1, 0, S3 * math.cos(rad(-30)), S3 * math.sin(rad(-30)))
    ph.dash(math.cos(rad(-60)), math.sin(rad(-60)), S3 * math.cos(rad(-30)), S3 * math.sin(rad(-30)))
    ph.angle(0.8, -30, 0, '30°', cls='sy thin', tcls='s b ty', ldx=26, ldy=2)
    return f.svg('Delta-connected load with line currents and the phasor relation between line and phase current')


# ------------------------------------------------------------------ 8. Example 24.1 currents
def yy_example():
    f = Fig(900, 420)
    f.text(230, 30, 'Line currents (Example 24.1)', 'l b ty')
    ph = Phasors(f, 230, 215, 6)
    ph.axes((-25, 28), (-26, 26), lab=False)
    ph.circle(24)
    ph.dash(0, 0, 28, 0, 'sm dash')
    ph.polar(24, -53.13, 'I_A = 24∠−53.13°', cls='sv', fcls='fv', tcls='tv', ldx=6, ldy=18)
    ph.polar(24, -173.13, 'I_B = 24∠−173.13°', cls='si', fcls='fi', tcls='ti', ldx=0, ldy=22, anchor='middle')
    ph.polar(24, 66.87, 'I_C = 24∠66.87°', cls='sp', fcls='fp', tcls='tp', ldx=6, ldy=-6)
    ph.polar(24, 0, '', cls='sm thin', fcls='fm', tcls='tm', head=6)
    f.text(ph.P(24, 0)[0] + 6, ph.P(24, 0)[1] - 6, 'V_{AN}', 's m', 'start')
    ph.angle(10, -53.13, 0, '53.13°', cls='sy thin', tcls='s b ty', ldx=8, ldy=6)
    # tip to tail
    f.text(660, 30, 'Tip to tail they close: I_N = 0', 'l b ty')
    ph2 = Phasors(f, 570, 175, 6)
    z = lambda m, a: (m * math.cos(rad(a)), m * math.sin(rad(a)))
    A = z(24, -53.13); B = z(24, -173.13); C = z(24, 66.87)
    ph2.vec(*A, 'I_A', 'sv', 'fv', 'tv', ldx=10, ldy=14)
    ph2.vec(*B, 'I_B', 'si', 'fi', 'ti', start=A, ldx=-6, ldy=-2, anchor='end')
    ph2.vec(*C, 'I_C', 'sp', 'fp', 'tp', start=(A[0] + B[0], A[1] + B[1]), ldx=-8, ldy=14, anchor='end')
    f.text(690, 120, 'Z_φ = 3 + j4 = 5∠53.13° Ω', 's b', 'start'); f.text(690, 144, 'V_φ = 120 V,  V_L = 207.8 V', 's', 'start')
    f.text(690, 168, 'I = 120 / 5 = 24 A each', 's', 'start')
    f.text(690, 192, 'P = 3 × 24² × 3 = 5184 W', 's b tg', 'start')
    f.text(690, 216, 'S = 8640 VA,  Q = 6912 var', 's', 'start')
    return f.svg('Balanced line currents of Example 24.1 shown as phasors and tip to tail summing to zero')


# ------------------------------------------------------------------ 9. two-wattmeter
def two_watt():
    f = Fig(900, 460)
    yA, yB, yC = 100, 200, 300
    x0, x1 = 50, 550
    for y, nm, tc in ((yA, 'A', 'tv'), (yB, 'B', 'ti'), (yC, 'C', 'tp')):
        f.wire((x0, y), (x1, y)); f.text(x0 - 10, y + 5, nm, 'l b ' + tc, 'end')
    # wattmeters
    f.rect(130, yA - 22, 80, 44, 'bxg', 6); f.text(170, yA + 5, 'W₁', 'l b ty')
    f.rect(330, yB - 22, 80, 44, 'bxg', 6); f.text(370, yB + 5, 'W₂', 'l b ty')
    f.rect(550, 70, 160, 260, 'bx', 10); f.text(630, 195, '3-wire load', 'l b'); f.text(630, 215, '(any load)', 's m')
    for y in (yA, yB, yC): f.dot(550, y, 3.5, 'fw')
    # potential leads (dashed): W1 from line A (after meter) to C ; W2 from line B to C
    f.line(240, yA, 240, yC, 'sy dash'); f.dot(240, yA, 3.5, 'fy'); f.dot(240, yC, 3.5, 'fy')
    f.line(440, yB, 440, yC, 'sy dash'); f.dot(440, yB, 3.5, 'fy'); f.dot(440, yC, 3.5, 'fy')
    f.text(250, 255, 'potential lead', 's m', 'start'); f.text(450, 270, 'potential lead', 's m', 'start')
    f.text(170, yA - 34, 'current coil in line A', 's m'); f.text(370, yB - 34, 'current coil in line B', 's m')
    f.rect(40, 350, 820, 92, 'bxg', 10)
    f.text(260, 376, 'W₁ = V_L I_L cos(30° − φ)', 'l b'); f.text(640, 376, 'W₂ = V_L I_L cos(30° + φ)', 'l b')
    f.text(260, 404, 'P = W₁ + W₂ = √3 V_L I_L cos φ', 's b ty'); f.text(640, 404, 'tan φ = √3 (W₁ − W₂) / (W₁ + W₂)   (balanced)', 's b ty')
    f.text(450, 426, 'Line C carries no wattmeter: it is the common (reference) line.', 's m')
    return f.svg('Two-wattmeter connection for measuring three-phase power in a three-wire system')


FIGS = {
    'l8_generator': generator,
    'l8_waves': waves,
    'l8_power_wave': power_wave,
    'l8_sequence': sequence,
    'l8_y_connection': y_connection,
    'l8_line_phase': line_phase,
    'l8_delta': delta,
    'l8_yy_example': yy_example,
    'l8_two_watt': two_watt,
}
