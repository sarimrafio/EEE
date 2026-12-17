import math
from svglib import Fig, Axes, Phasors, text


# ------------------------------------------------------------------ 1. independent vs dependent sources
def sources():
    f = Fig(900, 368)
    f.text(450, 24, 'Independent sources: circle', 'l b')
    f.text(450, 190, 'Dependent (controlled) sources: diamond', 'l b')
    # independent
    f.comp('V', 250, 130, 250, 60, 'E', 'fixed value', pos='right', pol=1)
    f.comp('I', 650, 130, 650, 60, 'I', 'fixed value', pos='right', pol=1)
    for x in (250, 650):
        f.terminal(x, 130, ''); f.terminal(x, 60, '')
    f.text(250, 160, 'its value never changes', 's m')
    f.text(650, 160, 'whatever the rest of the circuit does', 's m')
    # dependent
    spec = [
        ('VD', 120, 'μ V_x', 'voltage-controlled\nvoltage source (VCVS)', 'tv'),
        ('ID', 340, 'g V_x', 'voltage-controlled\ncurrent source (VCCS)', 'ti'),
        ('VD', 560, 'r I_x', 'current-controlled\nvoltage source (CCVS)', 'tv'),
        ('ID', 780, 'β I_x', 'current-controlled\ncurrent source (CCCS)', 'ti'),
    ]
    for kind, x, lab, desc, c in spec:
        f.comp(kind, x, 310, x, 240, lab, '', pos='right', pol=1)
        f.terminal(x, 310, ''); f.terminal(x, 240, '')
        l1, l2 = desc.split('\n')
        f.text(x, 338, l1, 's m'); f.text(x, 352, l2, 's m')
    f.text(450, 214, 'value = (a constant) × (a voltage or current somewhere else in the circuit)', 's m')
    return f.svg('Symbols of independent and dependent sources')


# ------------------------------------------------------------------ 2. source conversion
def conversion():
    f = Fig(900, 330)
    ty, by = 90, 250
    # left: voltage source in series with Z
    f.comp('V', 80, by, 80, ty, 'E', '', pos='left', pol=1)
    f.wire((80, ty), (110, ty))
    f.comp('Z', 110, ty, 260, ty, 'Z', '', pos='top')
    f.wire((260, ty), (320, ty)); f.wire((80, by), (320, by))
    f.terminal(320, ty, 'a', 'right'); f.terminal(320, by, 'b', 'right')
    f.text(200, 292, 'Voltage source E in SERIES with Z', 'l b')
    # right: current source in parallel with Z
    f.comp('I', 560, by, 560, ty, 'I', '', pos='left', pol=1)
    f.wire((560, ty), (700, ty)); f.wire((560, by), (700, by))
    f.dot(660, ty); f.dot(660, by)
    f.wire((660, ty), (660, ty + 30)); f.comp('Z', 660, ty + 30, 660, by - 30, 'Z', '', pos='right')
    f.wire((660, by - 30), (660, by))
    f.wire((700, ty), (760, ty)); f.wire((700, by), (760, by))
    f.terminal(760, ty, 'a', 'right'); f.terminal(760, by, 'b', 'right')
    f.text(660, 292, 'Current source I in PARALLEL with Z', 'l b')
    # middle arrows
    f.arrow(380, 150, 470, 150, 'sy', 'fy', 10)
    f.arrow(470, 190, 380, 190, 'sy', 'fy', 10)
    f.text(425, 138, 'I = E / Z', 'l b ty')
    f.text(425, 218, 'E = I · Z', 'l b ty')
    f.text(450, 24, 'Same Z, same terminals: seen from a–b the two boxes behave identically', 's m')
    return f.svg('Source conversion between a voltage source with series impedance and a current source with parallel impedance')


# ------------------------------------------------------------------ 3. two-mesh circuit
def mesh_circuit():
    f = Fig(860, 340)
    ty, by = 90, 260
    f.comp('V', 90, by, 90, ty, 'E₁', '31∠0° V', pos='left', pol=1)
    f.wire((90, ty), (100, ty))
    f.comp('Z', 100, ty, 330, ty, 'Z₁', '4 + j3 Ω', pos='top')
    f.wire((330, ty), (330, ty + 40))
    f.comp('Z', 330, ty + 40, 330, by - 40, 'Z₂', '−j4 Ω', pos='right')
    f.wire((330, by - 40), (330, by))
    f.comp('Z', 330, ty, 570, ty, 'Z₃', '6 Ω', pos='top')
    f.comp('V', 570, by, 570, ty, 'E₂', '16∠90° V', pos='right', pol=1)
    f.wire((90, by), (570, by))
    f.dot(330, ty); f.dot(330, by)
    f.loop(210, 175, 40, 'I₁', cw=True, cls='ti')
    f.loop(450, 175, 40, 'I₂', cw=True, cls='tg')
    f.text(210, 296, 'mesh 1', 's m'); f.text(450, 296, 'mesh 2', 's m')
    f.text(740, 175, 'In Z₂ the two', 's m', 'start'); f.text(740, 192, 'mesh currents meet:', 's m', 'start')
    f.text(740, 214, 'I₁ − I₂', 'l b ty', 'start')
    return f.svg('Two-mesh AC circuit with clockwise mesh currents')


# ------------------------------------------------------------------ 4. nodal ladder
def nodal_circuit():
    f = Fig(860, 320)
    ty, by = 100, 250
    f.comp('I', 80, by, 80, ty, 'I_s', '3∠0° A', pos='left', pol=1)
    f.wire((80, ty), (230, ty))
    f.node(230, ty, 'V₁', 'top')
    f.wire((230, ty), (230, ty + 50)); f.comp('Z', 230, ty + 50, 230, by - 50, 'Z_a', '−j10 Ω', pos='right'); f.wire((230, by - 50), (230, by))
    f.comp('Z', 230, ty, 480, ty, 'Z_b', '5 Ω', pos='top')
    f.node(480, ty, 'V₂', 'top')
    f.wire((480, ty), (480, ty + 50)); f.comp('Z', 480, ty + 50, 480, by - 50, 'Z_c', 'j10 Ω', pos='right'); f.wire((480, by - 50), (480, by))
    f.wire((80, by), (480, by)); f.dot(230, by); f.dot(480, by)
    f.gnd(355, by); f.text(385, by + 36, 'reference (0 V)', 's m', 'start')
    # KCL arrows leaving node 1
    f.arrow(212, ty + 8, 212, ty + 44, 'si', 'fi', 8); f.text(204, ty + 30, 'I_a', 's b ti', 'end')
    f.arrow(262, ty - 14, 318, ty - 14, 'si', 'fi', 8) if False else None
    f.text(580, 130, 'KCL at node 1:', 'l b', 'start')
    f.text(580, 158, '−I_s + V₁/Z_a + (V₁ − V₂)/Z_b = 0', 's m', 'start')
    f.text(580, 190, 'KCL at node 2:', 'l b', 'start')
    f.text(580, 218, '(V₂ − V₁)/Z_b + V₂/Z_c = 0', 's m', 'start')
    return f.svg('Two-node ladder network for nodal analysis')


# ------------------------------------------------------------------ 5. supernode
def supernode():
    f = Fig(860, 320)
    ty, by = 100, 250
    f.comp('I', 80, by, 80, ty, 'I_s', '5∠0° A', pos='left', pol=1)
    f.wire((80, ty), (200, ty)); f.node(200, ty, 'V₁', 'top')
    f.wire((200, ty), (200, ty + 50)); f.comp('Z', 200, ty + 50, 200, by - 50, 'Z_a', '4 Ω', pos='right'); f.wire((200, by - 50), (200, by))
    f.comp('V', 200, ty, 460, ty, 'E', '12∠0° V', pos='bottom', pol=-1)
    f.node(460, ty, 'V₂', 'top')
    f.wire((460, ty), (460, ty + 50)); f.comp('Z', 460, ty + 50, 460, by - 50, 'Z_b', '−j4 Ω', pos='right'); f.wire((460, by - 50), (460, by))
    f.wire((80, by), (460, by)); f.dot(200, by); f.dot(460, by); f.gnd(330, by)
    f.add('<rect x="165" y="46" width="430" height="176" rx="14" class="fn sy dash"/>')
    f.text(380, 28, 'one SUPERNODE: two nodes and the source treated as one node', 's b ty')
    f.text(630, 130, 'Supernode KCL:', 'l b', 'start')
    f.text(630, 158, 'I_s = V₁/Z_a + V₂/Z_b', 's m', 'start')
    f.text(630, 190, 'Plus, from the source:', 'l b', 'start')
    f.text(630, 218, 'V₁ − V₂ = E', 's m', 'start')
    return f.svg('Supernode: an ideal voltage source between two non-reference nodes')


# ------------------------------------------------------------------ 6. delta and wye
def delta_wye():
    f = Fig(900, 330)
    # delta
    a, b, c = (190, 50), (70, 250), (310, 250)
    f.comp('Z', a[0], a[1], b[0], b[1], 'Z_ab', '', pos='left')
    f.comp('Z', b[0], b[1], c[0], c[1], 'Z_bc', '', pos='bottom')
    f.comp('Z', c[0], c[1], a[0], a[1], 'Z_ca', '', pos='right')
    for p, n, ps in ((a, 'a', 'top'), (b, 'b', 'left'), (c, 'c', 'right')):
        f.terminal(p[0], p[1], n, ps)
    f.text(190, 312, 'Δ (delta) = π', 'l b')
    # wye
    n0 = (700, 165)
    A, B, C = (700, 50), (590, 250), (810, 250)
    f.comp('Z', A[0], A[1], n0[0], n0[1], 'Z_a', '', pos='right')
    f.comp('Z', B[0], B[1], n0[0], n0[1], '', '', pos='left'); f.text(618, 186, 'Z_b', 'l b', 'end')
    f.comp('Z', C[0], C[1], n0[0], n0[1], '', '', pos='right'); f.text(782, 186, 'Z_c', 'l b', 'start')
    f.dot(n0[0], n0[1])
    for p, n, ps in ((A, 'a', 'top'), (B, 'b', 'left'), (C, 'c', 'right')):
        f.terminal(p[0], p[1], n, ps)
    f.text(700, 312, 'Y (wye) = T', 'l b')
    f.arrow(400, 140, 490, 140, 'sy', 'fy', 10); f.arrow(490, 180, 400, 180, 'sy', 'fy', 10)
    f.text(445, 128, 'Δ → Y', 'l b ty'); f.text(445, 208, 'Y → Δ', 'l b ty')
    f.text(445, 280, 'same terminals a, b, c', 's m'); f.text(445, 296, 'same behaviour from outside', 's m')
    return f.svg('Delta and wye networks with the same three terminals')


# ------------------------------------------------------------------ 7. bridge before/after
def bridge():
    f = Fig(900, 340)

    def rl(p, q, txt, side=1, d=30):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        nx, ny = -(q[1] - p[1]) / L * side, (q[0] - p[0]) / L * side
        f.text(mx + nx * d, my + ny * d + 5, txt, 'l b')

    A, B, Cc, D = (50, 170), (190, 70), (190, 270), (330, 170)
    for p, q, t, sd in ((A, B, '30 Ω', -1), (A, Cc, '60 Ω', 1), (B, D, '10 Ω', -1), (Cc, D, '20 Ω', 1)):
        f.comp('R', p[0], p[1], q[0], q[1], '', '')
        rl(p, q, t, sd)
    f.comp('R', B[0], B[1], Cc[0], Cc[1], '', '')
    f.text(206, 175, '30 Ω', 'l b', 'start')
    f.dot(*B); f.dot(*Cc)
    f.terminal(*A, 'a', 'left'); f.terminal(*D, 'd', 'right')
    f.text(B[0], B[1] - 14, 'b', 'l b'); f.text(Cc[0], Cc[1] + 26, 'c', 'l b')
    f.text(190, 326, 'Bridge: no two resistors are in series or parallel', 's m')
    f.add('<path d="M395 170 L475 170" class="sy" /><polygon points="490,170 474,162 474,178" class="fy"/>')
    f.text(442, 150, 'Δ → Y', 'l b ty')
    ox = 520
    n = (ox + 120, 170)
    A2, B2, C2, D2 = (ox, 170), (ox + 215, 70), (ox + 215, 270), (ox + 330, 170)
    f.comp('R', A2[0], A2[1], n[0], n[1], '', '')
    f.text((A2[0] + n[0]) / 2, 140, '15 Ω', 'l b')
    for p, q, t, sd in ((n, B2, '7.5 Ω', -1), (n, C2, '15 Ω', 1), (B2, D2, '10 Ω', -1), (C2, D2, '20 Ω', 1)):
        f.comp('R', p[0], p[1], q[0], q[1], '', '')
        rl(p, q, t, sd)
    f.dot(*n); f.dot(*B2); f.dot(*C2)
    f.terminal(*A2, 'a', 'left'); f.terminal(*D2, 'd', 'right')
    f.text(B2[0], B2[1] - 14, 'b', 'l b'); f.text(C2[0], C2[1] + 26, 'c', 'l b')
    f.text(ox + 245, 326, 'After: only series and parallel left', 's m')
    return f.svg('Bridge circuit before and after a delta to wye conversion')


FIGS = {
    'l3_sources': sources, 'l3_conversion': conversion, 'l3_mesh_circuit': mesh_circuit,
    'l3_nodal_circuit': nodal_circuit, 'l3_supernode': supernode, 'l3_delta_wye': delta_wye, 'l3_bridge': bridge,
}
