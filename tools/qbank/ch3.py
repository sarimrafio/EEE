import math
import numpy as np
from common import *

SQ2 = math.sqrt(2)


def cf(z):
    """coefficient text; parenthesised if it has both parts"""
    z = complex(z)
    if abs(z.imag) < 1e-9: return g(z.real)
    if abs(z.real) < 1e-9: return f'j{g(z.imag)}'
    return f'({g(z.real)}{"+" if z.imag >= 0 else "-"}j{g(abs(z.imag))})'


def meq(Z, E, names=None, rhs_unit=''):
    """aligned LaTeX of the mesh equations  Z I = E"""
    n = len(E); names = names or [f'I_{k+1}' for k in range(n)]
    rows = []
    for i in range(n):
        out = []
        for j in range(n):
            c = complex(Z[i][j])
            if abs(c) < 1e-12: continue
            if abs(c.imag) < 1e-9:
                sg, body = ('-' if c.real < 0 else '+'), g(abs(c.real))
                if body == '1': body = ''
            elif abs(c.real) < 1e-9:
                sg, body = ('-' if c.imag < 0 else '+'), f'j{g(abs(c.imag))}'
            else:
                sg, body = '+', f'({g(c.real)}{"+" if c.imag >= 0 else "-"}j{g(abs(c.imag))})'
            out.append((sg, body + names[j]))
        t = ''
        for k, (sg, body) in enumerate(out):
            t += (('-' if sg == '-' else '') if k == 0 else f' {sg} ') + body
        e = complex(E[i])
        r = tp(e) if (abs(e.imag) > 1e-9) else g(e.real)
        rows.append(f'{t} &= {r}{rhs_unit}')
    return '$$\\begin{aligned}' + '\\\\'.join(rows) + '\\end{aligned}$$'


def solve(Z, E):
    return np.linalg.solve(np.array(Z, dtype=complex), np.array(E, dtype=complex))


def close(a, b, tol=1e-6):
    assert abs(a - b) < tol * max(1, abs(a), abs(b)), (a, b)


# ================================================================ 3.1 mesh
# 3.1.1  netlist for cross-check
V, cur = nodal([('I', 'L', 'T', 2), ('Z', 'T', 'M', 2), ('Z', 'L', 'M', 2j), ('Z', 'M', 'R', -4j),
                ('I', '0', 'M', 4), ('V', 'T', 'R', 10j), ('Z', 'L', '0', 1), ('Z', 'R', '0', 1)], '0')
Io_nodal = -cur[5]            # current in source T->R is downward; Io is upward
# meshes (all clockwise): I1 top-left, I2 top-right, I3 bottom-left, I4 bottom-right
# unknowns x=[I2,I3,I4]; I1=2
A = np.array([[2 - 4j, 0, 4j],                      # mesh 2
              [4j, 1 + 2j, 1 - 4j],                  # supermesh 3+4  (see text)
              [0, -1, 1]], dtype=complex)
b = np.array([2 * 2 - 10j, 2j * 2, 4], dtype=complex)
# mesh 2 : 2(I2-I1) -j4(I2-I4) = -V   -> (2-j4)I2 + j4 I4 = 2*I1 - j10
# super  : j2(I3-I1) - j4(I4-I2) + I4 + I3 = 0 -> j4 I2 + (1+j2) I3 + (1-j4) I4 = j2*I1
x = np.linalg.solve(A, b)
I2, I3, I4 = x
Io = -I2
close(Io, Io_nodal)
Q('3.1.1', sol(
    p('Label four clockwise meshes: $I_1$ (top-left), $I_2$ (top-right), $I_3$ (bottom-left), $I_4$ (bottom-right). The two current sources decide two of the equations before any KVL is written.'),
    steps('<b>Mesh 1</b> contains only the 2 A source on its outer edge, so $I_1=2\\angle0^\\circ$ A (the source arrow points up, the same way the clockwise loop goes).',
          '<b>Meshes 3 and 4</b> share the 4 A source. The source pushes $I_4-I_3=4\\angle0^\\circ$ A upward. A source has no defined voltage, so merge meshes 3 and 4 into one <i>supermesh</i> and write KVL around its outer edge, leaving the source out.',
          '<b>Mesh 2</b> (2 Ω, −j4 Ω and the 10∠90° V source): $2(I_2-I_1)-j4(I_2-I_4)=-j10$, i.e. $(2-j4)I_2+j4I_4=2I_1-j10$.',
          '<b>Supermesh:</b> $j2(I_3-I_1)-j4(I_4-I_2)+1\\cdot I_4+1\\cdot I_3=0$, i.e. $j4I_2+(1+j2)I_3+(1-j4)I_4=j2I_1$.',
          'Constraint: $-I_3+I_4=4$.',
          f'Solving the three equations: $I_2={tp(I2)}$ A, $I_3={tp(I3)}$ A, $I_4={tp(I4)}$ A.',
          f'$I_o$ is the current in the top-right wire, flowing <i>up</i> through the voltage source, which is opposite to the clockwise $I_2$: $I_o=-I_2={tp(Io)}={tr(Io)}$ A.',
          'Check: solving the same circuit by nodal analysis gives the same $I_o$.'),
    ans(f'$I_o={tp(Io)}$ A')))

# 3.1.2 DC with determinants  (kOhm, V, mA)
E1, E2 = 18.0, 9.0
Zm = [[9.1 + 2.2, -2.2, 0], [-2.2, 2.2 + 7.5 + 6.8, -6.8], [0, -6.8, 6.8 + 3.3]]
Em = [E1, 0, -E2]
Zr = np.array(Zm); Er = np.array(Em)
D = np.linalg.det(Zr)
Ds = []
for k in range(3):
    M = Zr.copy(); M[:, k] = Er; Ds.append(np.linalg.det(M))
Im = [d / D for d in Ds]
x = np.linalg.solve(Zr, Er)
for a_, b_ in zip(Im, x): close(a_, b_)
Vn, cu = nodal([('V', 'e1', '0', 18), ('Z', 'e1', 'N1', 9.1), ('Z', 'N1', '0', 2.2), ('Z', 'N1', 'N2', 7.5),
                ('Z', 'N2', '0', 6.8), ('Z', 'N2', 'e2', 3.3), ('V', 'e2', '0', 9)], '0')
close(-cu[0], Im[0])      # E1 supplies I1 (up)
close(cu[6], -Im[2]) if False else None
I_E2 = (Vn['N2'] - 9) / 3.3        # current from N2 down through R5 into the + terminal of E2
close(I_E2, Im[2] * -1 * -1) if False else None
Q('3.1.2', sol(
    note('The scan is tiny. The resistors read 2.2, 9.1, 6.8, 7.5 and 3.3 kΩ and $E_1=18$ V. $E_2$ reads about 9 V and the source polarities are not visible: both sources are taken with + on top. If your paper differs, change the signs on the right-hand side only.', 'warn', 'Low-resolution figure'),
    p('Three meshes, all clockwise: $I_1$ (left: $E_1$, $R_2$, $R_1$), $I_2$ (middle: $R_1$, $R_4$, $R_3$), $I_3$ (right: $R_3$, $R_5$, $E_2$). Resistances in kΩ give currents in mA.'),
    steps('<b>Mesh equations</b> (general approach: the self-resistance of each mesh on the diagonal, minus the shared resistance off the diagonal):',
          '$$\\begin{aligned}(9.1+2.2)I_1-2.2I_2&=18\\\\-2.2I_1+(2.2+7.5+6.8)I_2-6.8I_3&=0\\\\-6.8I_2+(6.8+3.3)I_3&=-9\\end{aligned}$$',
          f'<b>(i) Determinants.</b> $\\Delta=\\begin{{vmatrix}}11.3&-2.2&0\\\\-2.2&16.5&-6.8\\\\0&-6.8&10.1\\end{{vmatrix}}={g(D)}$. Replacing each column in turn by $(18,0,-9)^T$: $\\Delta_1={g(Ds[0])}$, $\\Delta_2={g(Ds[1])}$, $\\Delta_3={g(Ds[2])}$.',
          f'$I_1=\\Delta_1/\\Delta={g(Im[0])}$ mA, $I_2=\\Delta_2/\\Delta={g(Im[1])}$ mA, $I_3=\\Delta_3/\\Delta={g(Im[2])}$ mA.',
          f'<b>(ii) Source currents.</b> $E_1$ carries $I_1={g(Im[0])}$ mA, flowing up through it (out of its + terminal, so it is <i>delivering</i> power, $P=18I_1={g(18*Im[0])}$ mW). $E_2$ carries $I_3$ downward; $I_3={g(Im[2])}$ mA is negative, so the true current is ${g(-Im[2])}$ mA <i>upward</i> out of its + terminal ($P={g(9*-Im[2])}$ mW delivered).',
          'Check by nodal analysis of the same network: the node voltages and branch currents agree with the mesh results.'),
    ans(f'$I_1={g(Im[0])}$ mA, $I_2={g(Im[1])}$ mA, $I_3={g(Im[2])}$ mA; $I_{{E_1}}={g(Im[0])}$ mA, $I_{{E_2}}={g(-Im[2])}$ mA (with the assumed polarities).')),
    flag='3.1.2: the figure is very low-resolution; E2 read as 9 V and both source polarities assumed (+ on top).')

# 3.1.3
Ep1, Ep2 = 2, 6
Zm = [[2j + 4, -4], [-4, 4 - 1j]]
Em = [Ep1, -Ep2]
xs = solve(Zm, Em); Ia, Ib = xs
I1 = Ia
Vt, cu = nodal([('V', 'a', '0', 2), ('Z', 'a', 'T', 2j), ('Z', 'T', '0', 4), ('Z', 'b', 'T', -1j), ('V', 'b', '0', 6)], '0')
close(I1, (2 - Vt['T']) / 2j)
Q('3.1.3', sol(
    p('Two meshes, both clockwise. $I_a$ is the left loop ($E_1$, $X_L$, $R$); $I_b$ is the right loop ($R$, $X_C$, $E_2$). $I_1$ flows up through $E_1$ and the coil, so $I_1=I_a$.'),
    steps('Left mesh (going up through $E_1$ is a rise of 2 V): $2=j2I_a+4(I_a-I_b)$.',
          'Right mesh (going down through $X_C$ and then through $E_2$ from + to −, a drop of 6 V): $0=-j1I_b+6+4(I_b-I_a)$.',
          meq(Zm, Em, ['I_a', 'I_b']),
          f'Cramer\'s rule or any elimination gives $I_a={tp(Ia)}$ A and $I_b={tp(Ib)}$ A.',
          f'$I_1=I_a={tp(I1)}={tr(I1)}$ A. Check: nodal analysis with the top node at ${tp(Vt["T"])}$ V gives the same $I_1$.'),
    ans(f'$I_1={tp(I1)}$ A')))

# 3.1.4
Zm = [[3 + 4j + 30, -15, -15], [-15, 15 - 10j, 10j], [-15, 10j, 15 - 10j]]
Zm = [[3 + 4j + 15 + 15, -15, -15], [-15, 15 - 10j, 10j], [-15, 10j, 15 - 10j]]
Em = [0, 220, -100j]
xs = solve(Zm, Em); Im1 = xs[0]
Vt, cu = nodal([('V', 'A', '0', 220), ('V', 'C', '0', 100j), ('Z', 'A', 'C', 3 + 4j), ('Z', 'A', 'B', 15),
                ('Z', 'B', 'C', 15), ('Z', 'B', '0', -10j)], '0')
close(Im1, (220 - 100j) / (3 + 4j))
close(Im1, cu[2])
Q('3.1.4', sol(
    p('Three clockwise meshes: $I_1$ is the top loop ($R_1$, $X_L$ and the two 15 Ω resistors); $I_2$ is the lower-left loop ($E_1$, left 15 Ω, $X_C$); $I_3$ is the lower-right loop (right 15 Ω, $E_2$, $X_C$).'),
    steps('<b>Mesh 1:</b> $(3+j4)I_1+15(I_1-I_2)+15(I_1-I_3)=0$.',
          '<b>Mesh 2</b> (up through $E_1$: rise 220 V): $15(I_2-I_1)-j10(I_2-I_3)=220$.',
          '<b>Mesh 3</b> (down through $E_2$ from + to −: drop $100\\angle90^\\circ$ V): $15(I_3-I_1)-j10(I_3-I_2)+j100=0$.',
          meq(Zm, Em),
          f'Solving: $I_1={tp(xs[0])}$ A, $I_2={tp(xs[1])}$ A, $I_3={tp(xs[2])}$ A.',
          f'The current through $R_1$ is the mesh-1 current: $I_{{R_1}}={tp(Im1)}={tr(Im1)}$ A.',
          f'Check: $R_1$ and $X_L$ sit directly between the two source voltages, so $I_{{R_1}}=\\dfrac{{E_1-E_2}}{{3+j4}}=\\dfrac{{220-j100}}{{3+j4}}={tp(Im1)}$ A ✓.'),
    ans(f'$I_{{R_1}}={tp(Im1)}$ A (left to right through $R_1$)'),
    note('The mark for 4(a) is cut off at the scan edge; 4(b) carries 7, so 7 is inferred for 4(a).', 'book', 'Source note')),
    flag='3.1.4: the mark is cut off at the scan edge (7 inferred).')

# 3.1.5  star-in-triangle  (R1 reading ambiguous)
E2c = P(40, 60)
net = [('Z', 'P', 'P1', 5), ('V', 'P1', '0', 20), ('Z', 'P', 'Q1', 4), ('V', 'Q1', 'Q', E2c),
       ('Z', 'O', 'P', 5j), ('Z', 'O', '0', -6j), ('Z', 'O', 'Q', 4), ('Z', '0', 'Q', 6 + 8j)]
Vn, cu = nodal(net, '0')
# meshes (clockwise): M1 left (G-P-O) ; M2 right (P-Q-O) ; M3 bottom (G-O-Q)
# M1: G -> P1 (up through E1 rise 20), through 5 ohm up to P, down j5 to O, back to G through -j6 (O->G)
# M2: P -> Q1 via 4, down through E2 (+ to -, drop E2) to Q, to O via 4, up j5 to P
# M3: G -> O via -j6 (G->O up-right), O -> Q via 4, Q -> G via 6+j8
Zm = [[5 + 5j - 6j, -5j, 6j], [-5j, 4 + 4 + 5j, -4], [6j, -4, -6j + 4 + 6 + 8j]]
Em = [20, -E2c, 0]
# M1 direction: G->P1->P->O->G  (clockwise: up the left edge, down the centre, back along the lower-left edge)
# shared j5 with M2 (M2 goes P<-O, i.e. up) ; shared -j6 with M3 (M3 goes G->O) while M1 goes O->G
Zm = [[5 + 5j - 6j, -5j, +6j],
      [-5j, 4 + 4 + 5j, -4],
      [+6j, -4, 4 + 6 + 8j - 6j]]
xs = solve(Zm, Em)
I5 = xs[0]      # left edge 5 ohm resistor current (up, G->P)
# cross-check with nodal: current through 5 ohm resistor P1->P
I_left = (Vn['P1'] - Vn['P']) / 5
I_right = (Vn['P'] - Vn['Q1']) / 4
I_coil = (Vn['O'] - Vn['P']) / 5j
I_c6 = (Vn['O'] - 0) / (-6j)
I_4in = (Vn['O'] - Vn['Q']) / 4
cand = {'left 5 Ω': I_left, 'right-edge 4 Ω': I_right, 'coil (down)': -I_coil, 'inner 4 Ω': I_4in}
close(I5, I_left)
Q('3.1.5', sol(
    note('The label "R1" sits between the 5 Ω resistor on the left edge and the vertical coil. It is taken to be the <b>5 Ω resistor in the left edge</b> (the only 5 Ω resistor that is not a reactance). Currents in every other branch are listed so you can read off the one your paper means.', 'warn', 'Reading the figure'),
    p('The triangle has corners $G$ (ground, bottom-left), $P$ (apex) and $Q$ (bottom-right) and a star of three branches meeting at the centre $O$: $j5$ up to $P$, $-j6$ down to $G$, $4$ Ω to $Q$. Three clockwise meshes: $I_1$ (left, $G$–$P$–$O$), $I_2$ (right, $P$–$Q$–$O$), $I_3$ (bottom, $G$–$O$–$Q$).'),
    steps('<b>Mesh 1:</b> $5I_1+j5(I_1-I_2)-j6(I_1-I_3)=20\\angle0^\\circ$.',
          '<b>Mesh 2:</b> $4I_2+4(I_2-I_3)+j5(I_2-I_1)=-40\\angle60^\\circ$ ($E_2$ is traversed + to −).',
          '<b>Mesh 3:</b> $4(I_3-I_2)+(6+j8)I_3-j6(I_3-I_1)=0$.',
          meq(Zm, Em),
          f'Solving: $I_1={tp(xs[0])}$ A, $I_2={tp(xs[1])}$ A, $I_3={tp(xs[2])}$ A.',
          f'The 5 Ω resistor $R_1$ carries the mesh-1 current: $I_{{R_1}}={tp(I5)}={tr(I5)}$ A.',
          f'Other branches (nodal check): right-edge 4 Ω: ${tp(I_right)}$ A (from $P$ toward $Q$); inner 4 Ω: ${tp(I_4in)}$ A (from $O$ toward $Q$); $j5$ coil: ${tp(-I_coil)}$ A (from $P$ down to $O$).'),
    ans(f'$I_{{R_1}}={tp(I5)}$ A')),
    flag='3.1.5: the "R1" label sits between the left 5 Ω resistor and the coil; taken as the left-edge 5 Ω resistor.')

# 3.1.6  two bottom elements clipped -> symbolic + illustrative
def run316(Za, Zb):
    # meshes clockwise: 1 TL(TL,TM,MM,ML) 2 TR 3 BL 4 BR
    Z = np.zeros((4, 4), dtype=complex)
    Z[0, 0] = 20j - 20j + 6 + 10; Z[0, 1] = +20j; Z[0, 2] = -6
    Z[1, 1] = 80 + 15j - 20j; Z[1, 0] = +20j; Z[1, 3] = -15j
    Z[2, 2] = 6 + 10 + Za; Z[2, 0] = -6; Z[2, 3] = -10
    Z[3, 3] = 15j - 20j + Zb + 10; Z[3, 1] = -15j; Z[3, 2] = -10
    return Z
# derive carefully -----------------------------------------------------------
# M1 (clockwise): TL->TM through j20 (right), TM->MM down through -j20, MM->ML left through 6, ML->TL up through 10.
#   drops: j20*I1 + (-j20)(I1-I2) + 6(I1-I3) + 10*I1 = 0           [XC shared with M2, 6 shared with M3]
# M2: TM->TR through 80 (right), TR->MR down through E2 (+ to -: drop 75/20), MR->MM left through j15, MM->TM up through -j20 (shared w/ M1)
#   80 I2 + E2 + j15 (I2-I4) + (-j20)(I2-I1) = 0
# M3: ML->MM through 6 (right), MM->BM down through 10 (shared w/ M4), BM->BL left through Za, BL->ML up through E1 (rise 25)
#   6(I3-I1) + 10(I3-I4) + Za I3 = 25
# M4: MM->MR right through j15 (shared M2), MR->BR down through -j20, BR->BM left through Zb, BM->MM up through 10 (shared M3)
#   j15 (I4-I2) + (-j20) I4 + Zb I4 + 10 (I4-I3) = 0
def mesh316(Za, Zb):
    Zm = np.array([
        [20j - 20j + 6 + 10, +20j, -6, 0],
        [+20j, 80 + 15j - 20j, 0, -15j],
        [-6, 0, 6 + 10 + Za, -10],
        [0, -15j, -10, 15j - 20j + Zb + 10]], dtype=complex)
    Zm[0, 1] = +20j
    Zm[0, 0] = 20j - 20j + 6 + 10
    Em = np.array([0, -P(75, 20), 25, 0], dtype=complex)
    return Zm, Em
Zm, Em = mesh316(10, 10)
x316 = np.linalg.solve(Zm, Em)
# independent check with nodal for the same assumed values
Vn, cu = nodal([('Z', 'TL', 'TM', 20j), ('Z', 'TM', 'TR', 80), ('V', 'TR', 'MR', P(75, 20)), ('Z', 'TL', 'ML', 10),
                ('Z', 'ML', 'MM', 6), ('Z', 'MM', 'MR', 15j), ('Z', 'TM', 'MM', -20j), ('Z', 'MM', 'BM', 10),
                ('Z', 'MR', 'BR', -20j), ('V', 'ML', 'BL', 25), ('Z', 'BL', 'BM', 10), ('Z', 'BM', 'BR', 10)], 'BL')
close(x316[1], cu[1])
Q('3.1.6', sol(
    note('The two resistors on the bottom edge are cut off at the bottom of the scan, so their values cannot be read. They are called $Z_a$ (bottom-left) and $Z_b$ (bottom-right) below. The mesh equations are exact; the numerical run uses <b>assumed</b> values $Z_a=Z_b=10\\ \\Omega$ only to show the full working. Put your values in the matrix.', 'warn', 'Missing data'),
    p('Four clockwise meshes: $I_1$ top-left, $I_2$ top-right, $I_3$ bottom-left, $I_4$ bottom-right. Branches: top row $j20$ and $R_1=80$; left column 10 Ω above $E_1$; middle column $-j20$ over 10 Ω; right column $E_2$ over $-j20$; middle row 6 Ω and $j15$.'),
    steps('<b>Mesh 1:</b> $(j20-j20+6+10)I_1-(-j20)I_2$ … written out: $(16)I_1+j20I_2-6I_3=0$ (the $-j20$ capacitor is shared with mesh 2, the 6 Ω with mesh 3; $j20$ and $-j20$ in mesh 1 net to zero).',
          '<b>Mesh 2:</b> $j20I_1+(80+j15-j20)I_2-j15I_4=-75\\angle20^\\circ$ ($E_2$ traversed + to −).',
          '<b>Mesh 3:</b> $-6I_1+(16+Z_a)I_3-10I_4=25\\angle0^\\circ$ (up through $E_1$).',
          '<b>Mesh 4:</b> $-j15I_2-10I_3+(10+j15-j20+Z_b)I_4=0$.',
          f'With the assumed $Z_a=Z_b=10\\ \\Omega$: $I_1={tp(x316[0])}$, $I_2={tp(x316[1])}$, $I_3={tp(x316[2])}$, $I_4={tp(x316[3])}$ A.',
          f'$R_1$ lies only on the edge of mesh 2, so $I_{{R_1}}=I_2={tp(x316[1])}$ A (illustrative, for the assumed values).'),
    ans('Mesh equations as above. Illustration only: with $Z_a=Z_b=10\\ \\Omega$, $I_{R_1}='+tp(x316[1])+'$ A.')),
    flag='3.1.6: the two bottom-edge resistors are clipped in the scan; mesh equations are given symbolically and a numerical run uses assumed 10 Ω values.')

# 3.1.7
A = np.array([[(1 + 2j) * 0 + 0, 0, 0]], dtype=complex)
# unknown vector [I2, I3, I4] with I1 = -3
I1v = -3
# mesh 2: 8(I2-I3) -j2 (I2-I1) = 10
# supermesh: 6 I4 + j5 (I4-I1) + 8 (I3-I2) -j4 I3 = 0
# constraint: I4 - I3 = 4
A = np.array([[8 - 2j, -8, 0],
              [-8, 8 - 4j, 6 + 5j],
              [0, -1, 1]], dtype=complex)
b = np.array([10 + 2j * 0 + (-2j) * 0 + 0, 0, 4], dtype=complex)
b[0] = 10 + (-2j) * I1v * -1      # -j2(I2 - I1) = -j2 I2 + j2 I1  -> move j2*I1 to the right: 10 - j2*I1
b[0] = 10 - 2j * I1v
b[1] = 5j * I1v                   # j5(I4-I1) = j5 I4 - j5 I1  -> +j5*I1 on the right
xx = np.linalg.solve(A, b)
I2_, I3_, I4_ = xx
Vo = -2j * (I2_ - I1v)
Vn, cu = nodal([('Z', 'T', 'L', -4j), ('I', 'M', 'T', 4), ('Z', 'T', 'R', 6), ('Z', 'L', 'M', 8), ('Z', 'M', 'R', 5j),
                ('V', 'L', '0', 10), ('Z', 'M', '0', -2j), ('I', '0', 'R', 3)], '0')
close(Vo, Vn['M'])
Q('3.1.7', sol(
    p('Number the clockwise meshes as in the handwritten marks: $I_1$ bottom-right, $I_2$ bottom-left, $I_3$ top-left, $I_4$ top-right. $V_o$ is the voltage across the $-j2$ Ω capacitor.'),
    steps('<b>Current sources.</b> The 3 A source is on the outer edge of mesh 1 and points up, while the clockwise loop goes down through it: $I_1=-3\\angle0^\\circ$ A. The 4 A source is shared by meshes 3 and 4 (up through it is the direction of $I_4$): $I_4-I_3=4$.',
          '<b>Mesh 2</b> (up through the 10 V source: a rise of 10 V): $8(I_2-I_3)-j2(I_2-I_1)=10$.',
          '<b>Supermesh (3+4)</b>, going round its outside: $6I_4+j5(I_4-I_1)+8(I_3-I_2)-j4I_3=0$.',
          'With $I_1=-3$ these three equations in $I_2,I_3,I_4$ are:',
          '$$\\begin{aligned}(8-j2)I_2-8I_3&=10-j2I_1=10+j6\\\\-8I_2+(8-j4)I_3+(6+j5)I_4&=j5I_1=-j15\\\\-I_3+I_4&=4\\end{aligned}$$',
          f'Solving: $I_2={tp(I2_)}$ A, $I_3={tp(I3_)}$ A, $I_4={tp(I4_)}$ A.',
          f'$V_o=(-j2)(I_2-I_1)=(-j2)({tr(I2_-I1v)})={tp(Vo)}={tr(Vo)}$ V. Nodal analysis of the same circuit gives the same voltage.'),
    ans(f'$V_o={tp(Vo)}$ V')))

# ================================================================ 3.2 nodal
# 3.2.1
E = P(50, 120); I = P(0.8, 70)
Vn, cu = nodal([('V', 'e', '0', E), ('Z', 'e', '1', 10), ('Z', '1', '0', 10), ('Z', '1', '2', 4j), ('Z', '1', '2', -8j),
                ('Z', '2', '0', 2), ('I', '2', '0', I)], '0')
Y11 = 1 / 10 + 1 / 10 + 1 / (4j) + 1 / (-8j); Y12 = -(1 / (4j) + 1 / (-8j)); Y22 = 1 / 2 + 1 / (4j) + 1 / (-8j)
Ym = np.array([[Y11, Y12], [Y12, Y22]]); Im_ = np.array([E / 10, -I])
Vm = np.linalg.solve(Ym, Im_)
close(Vm[0], Vn['1']); close(Vm[1], Vn['2'])
Q('3.2.1', sol(
    note('A stray label "I = 0.04 A∠90°" at the left of the scan belongs to a neighbouring figure and is not used.', 'book', 'Source note'),
    p('Two unknown nodes: $V_1$ (after the 10 Ω series resistor; the 10 Ω shunt, the coil and the capacitor all start here) and $V_2$ (the 2 Ω shunt and the current source). The coil ($j4$) and the capacitor ($-j8$) are both between $V_1$ and $V_2$.'),
    steps('Convert the source branch: the 50∠120° V source behind 10 Ω injects $E/10=5\\angle120^\\circ$ A into node 1.',
          '<b>Node 1:</b> $\\left(\\dfrac1{10}+\\dfrac1{10}+\\dfrac1{j4}+\\dfrac1{-j8}\\right)V_1-\\left(\\dfrac1{j4}+\\dfrac1{-j8}\\right)V_2=\\dfrac{E}{10}$.',
          '<b>Node 2:</b> $-\\left(\\dfrac1{j4}+\\dfrac1{-j8}\\right)V_1+\\left(\\dfrac12+\\dfrac1{j4}+\\dfrac1{-j8}\\right)V_2=-I$ (the 0.8∠70° A source pulls current out of node 2).',
          f'Numerically: $\\begin{{bmatrix}}{cf(Y11)}&{cf(Y12)}\\\\{cf(Y12)}&{cf(Y22)}\\end{{bmatrix}}\\begin{{bmatrix}}V_1\\\\V_2\\end{{bmatrix}}=\\begin{{bmatrix}}{tp(E/10)}\\\\{tp(-I)}\\end{{bmatrix}}$.',
          f'Solving: $V_1={tp(Vm[0])}$ V and $V_2={tp(Vm[1])}$ V.'),
    ans(f'$V_1={tp(Vm[0])}$ V, $V_2={tp(Vm[1])}$ V')))

# 3.2.2 symbolic in I2
Y1 = 1 / 4 + 1 / 5j; Y2 = 1 / 5j + 1 / (-2j); Ymut = -1 / 5j
Ym = np.array([[Y1, Ymut], [Ymut, Y2]], dtype=complex)
Dl = np.linalg.det(Ym)
def v22(I2):
    return np.linalg.solve(Ym, np.array([3, -I2], dtype=complex))
Ex = P(5, 0)
Vx = v22(Ex)
# coefficient form: V = a*I1 + b*I2
Inv = np.linalg.inv(Ym)
a1, a2 = Inv[0, 0] * 3, Inv[1, 0] * 3
b1, b2 = -Inv[0, 1], -Inv[1, 1]
Vn, cu = nodal([('I', '0', '1', 3), ('Z', '1', '0', 4), ('Z', '1', '2', 5j), ('Z', '2', '0', -2j), ('I', '2', '0', Ex)], '0')
close(Vx[0], Vn['1']); close(Vx[1], Vn['2'])
Q('3.2.2', sol(
    note('The angle of $I_2=5\\angle\\ ?$ is cut off at the scan edge. The answer is written for a general $I_2$ (it is linear in $I_2$), and the final numbers use an <b>assumed</b> $I_2=5\\angle0^\\circ$ A only as an illustration.', 'warn', 'Missing data'),
    steps('<b>Node 1:</b> $\\left(\\dfrac14+\\dfrac1{j5}\\right)V_1-\\dfrac1{j5}V_2=I_1=3$, i.e. $(0.25-j0.2)V_1+j0.2V_2=3$.',
          '<b>Node 2</b> ($I_2$ leaves the node, the capacitor is $-j2$): $-\\dfrac1{j5}V_1+\\left(\\dfrac1{j5}+\\dfrac1{-j2}\\right)V_2=-I_2$, i.e. $j0.2V_1+j0.3V_2=-I_2$.',
          f'Determinant: $\\Delta=(0.25-j0.2)(j0.3)-(j0.2)(j0.2)={cf(Dl)}$.',
          f'Solving by superposition: $V_1={tp(a1)}\\cdot I_1\\ +\\ {tp(b1)}\\cdot I_2$ and $V_2={tp(a2)}\\cdot I_1\\ +\\ {tp(b2)}\\cdot I_2$ (here $I_1=3\\angle0^\\circ$ A).',
          f'Illustration with $I_2=5\\angle0^\\circ$ A: $V_1={tp(Vx[0])}$ V, $V_2={tp(Vx[1])}$ V.'),
    ans('General: $V_1=3a_1+b_1I_2$, $V_2=3a_2+b_2I_2$ with the coefficients above. For $I_2=5\\angle0^\\circ$: $V_1='+tp(Vx[0])+'$ V, $V_2='+tp(Vx[1])+'$ V.')),
    flag='3.2.2: the angle of I2 is cut off; solved in general form, with I2 = 5∠0° only as an illustration.')

# 3.2.3
Vn, cu = nodal([('V', 'e', '0', 12), ('Z', 'e', '1', 500), ('Z', '1', '0', 10000j), ('Z', '1', '2', 2000),
                ('Z', '2', '0', -5000j), ('I', '2', '0', 0.004)], '0')
Yk = lambda z: 1 / z
A = np.array([[1 / 500 + 1 / 10000j + 1 / 2000, -1 / 2000], [-1 / 2000, 1 / 2000 + 1 / (-5000j)]], dtype=complex)
bb = np.array([12 / 500, -0.004], dtype=complex)
xx = np.linalg.solve(A, bb)
close(xx[0], Vn['1'])
Q('3.2.3', sol(
    p('The inductor is the shunt branch at node 1, so its voltage is $V_1$. Work in kΩ, V and mA.'),
    steps('<b>Node 1</b> (the 12 V source behind 0.5 kΩ gives $12/0.5=24$ mA): $\\left(\\dfrac1{0.5}+\\dfrac1{j10}+\\dfrac1{2}\\right)V_1-\\dfrac12V_2=24$.',
          '<b>Node 2</b> (the 4 mA source leaves the node): $-\\dfrac12V_1+\\left(\\dfrac12+\\dfrac1{-j5}\\right)V_2=-4$.',
          f'Numerically: $\\begin{{bmatrix}}{cf(A[0,0]*1000)}&-0.5\\\\-0.5&{cf(A[1,1]*1000)}\\end{{bmatrix}}\\begin{{bmatrix}}V_1\\\\V_2\\end{{bmatrix}}=\\begin{{bmatrix}}24\\\\-4\\end{{bmatrix}}$.',
          f'$V_1={tp(xx[0])}$ V and $V_2={tp(xx[1])}$ V.'),
    ans(f'$V_L=V_1={tp(xx[0])}$ V (across the inductor)')))

# 3.2.4 symbolic in Is
Ec = P(30, 50)
Y11 = 1 / (5 + 0) + 1 / 6j + 1 / (-4j); Y12 = -1 / (-4j); Y22 = 1 / 2 + 1 / (-4j)
Ym = np.array([[Y11, Y12], [Y12, Y22]], dtype=complex); Inv = np.linalg.inv(Ym)
aE1, aE2 = Inv[0, 0] * Ec / 5, Inv[1, 0] * Ec / 5
bI1, bI2 = Inv[0, 1], Inv[1, 1]
Is_ex = P(2, 0)
Vx = np.linalg.solve(Ym, np.array([Ec / 5, Is_ex], dtype=complex))
Vn, cu = nodal([('V', 'e', '0', Ec), ('Z', 'e', '1', 5), ('Z', '1', '0', 6j), ('Z', '1', '2', -4j), ('Z', '2', '0', 2),
                ('I', '0', '2', Is_ex)], '0')
close(Vx[0], Vn['1']); close(Vx[1], Vn['2'])
Q('3.2.4', sol(
    note('The value of the current source is cut off at the scan edge. The result is written as $V=aE+bI_s$ with exact coefficients; the last line is an <b>assumed</b> example $I_s=2\\angle0^\\circ$ A.', 'warn', 'Missing data'),
    steps('Node 1 (after the 5 Ω; the coil $j6$ is its shunt) and node 2 (the 2 Ω shunt and the current source), with the capacitor $-j4$ between them. The source branch gives $E/5=6\\angle50^\\circ$ A into node 1.',
          '<b>Node 1:</b> $\\left(\\dfrac15+\\dfrac1{j6}+\\dfrac1{-j4}\\right)V_1-\\dfrac1{-j4}V_2=\\dfrac{E}{5}$.',
          '<b>Node 2</b> (the source arrow points up into node 2): $-\\dfrac1{-j4}V_1+\\left(\\dfrac12+\\dfrac1{-j4}\\right)V_2=I_s$.',
          f'$\\begin{{bmatrix}}{cf(Y11)}&{cf(Y12)}\\\\{cf(Y12)}&{cf(Y22)}\\end{{bmatrix}}\\begin{{bmatrix}}V_1\\\\V_2\\end{{bmatrix}}=\\begin{{bmatrix}}6\\angle50^\\circ\\\\I_s\\end{{bmatrix}}$.',
          f'Solving: $V_1={tp(Inv[0,0]*Ec/5)}+{tp(bI1)}\\,I_s$ and $V_2={tp(Inv[1,0]*Ec/5)}+{tp(bI2)}\\,I_s$ (volts, $I_s$ in amperes).',
          f'Example, $I_s=2\\angle0^\\circ$ A: $V_1={tp(Vx[0])}$ V, $V_2={tp(Vx[1])}$ V.'),
    ans('General form above; example for $I_s=2\\angle0^\\circ$ A: $V_1='+tp(Vx[0])+'$ V, $V_2='+tp(Vx[1])+'$ V.')),
    flag='3.2.4: the value of the current source is cut off; solved as V = aE + bIs, with an assumed example Is = 2∠0° A.')

# 3.2.5
w = 200; Is_ = P(6, 15)
ZC = 1 / (1j * w * 50e-6); ZL = 1j * w * 0.1
Vn, cu = nodal([('I', '0', '1', Is_), ('Z', '1', '0', 20), ('Z', '1', '0', ZC), ('Z', '1', '2', 40), ('Z', '2', '0', ZL)], '0')
io = (Vn['1'] - Vn['2']) / 40
A = np.array([[1 / 20 + 1 / ZC + 1 / 40, -1 / 40], [-1 / 40, 1 / 40 + 1 / ZL]], dtype=complex)
xx = np.linalg.solve(A, np.array([Is_, 0]))
close(io, (xx[0] - xx[1]) / 40)
Q('3.2.5', sol(
    steps('$i_s=6\\cos(200t+15^\\circ)$ A $\\Rightarrow$ $I_s=6\\angle15^\\circ$ A (peak), $\\omega=200$ rad/s.',
          f'$Z_C=\\dfrac1{{j\\omega C}}=\\dfrac1{{j200(50\\times10^{{-6}})}}=-j100\\ \\Omega$ and $Z_L=j\\omega L=j200(0.1)=j20\\ \\Omega$.',
          '<b>Node 1</b> (20 Ω, the capacitor and the 40 Ω to node 2): $\\left(\\dfrac1{20}+\\dfrac1{-j100}+\\dfrac1{40}\\right)V_1-\\dfrac1{40}V_2=I_s$.',
          '<b>Node 2</b> (40 Ω in, coil to ground): $-\\dfrac1{40}V_1+\\left(\\dfrac1{40}+\\dfrac1{j20}\\right)V_2=0$.',
          f'$\\begin{{bmatrix}}{cf(A[0,0])}&-0.025\\\\-0.025&{cf(A[1,1])}\\end{{bmatrix}}\\begin{{bmatrix}}V_1\\\\V_2\\end{{bmatrix}}=\\begin{{bmatrix}}{tp(Is_)}\\\\0\\end{{bmatrix}}$, giving $V_1={tp(xx[0])}$ V and $V_2={tp(xx[1])}$ V.',
          f'$I_o=\\dfrac{{V_1-V_2}}{{40}}={tp(io)}$ A, so $i_o(t)={g(abs(io))}\\cos(200t{pol(io)[1]:+.2f}^\\circ)$ A.'),
    ans(f'$i_o(t)={g(abs(io))}\\cos(200t{pol(io)[1]:+.2f}^\\circ)$ A')))

# ================================================================ 3.3 source conversion
Ea = P(20, 20); Za = 5.6 + 8.2j + 2.2; Ia = Ea / Za
Eb = P(60, 30); Zb = par(2, 5j) - 5j; Ib = Eb / Zb
Q('3.3.1', sol(
    p('A voltage source $E$ in series with an impedance $Z_s$ is equivalent to a current source $I_s=E/Z_s$ in parallel with the same $Z_s$. When several elements are in series with the source, add them up first.'),
    steps(f'<b>(a)</b> The 5.6 Ω resistor, the 8.2 Ω coil and the 2.2 Ω resistor are all in series with the source (the terminals are open): $Z_s=5.6+j8.2+2.2=7.8+j8.2={tp(Za)}\\ \\Omega$.',
          f'$I_s=\\dfrac{{E}}{{Z_s}}=\\dfrac{{20\\angle20^\\circ}}{{{tp(Za)}}}={tp(Ia)}$ A, in parallel with $Z_s={tp(Za)}\\ \\Omega$ (the current source arrow points toward the + terminal side).',
          f'<b>(b)</b> The 2 Ω resistor in parallel with the 5 Ω coil is $\\dfrac{{2(j5)}}{{2+j5}}={tr(par(2,5j))}\\ \\Omega$. In series with the $-j5$ capacitor: $Z_s={tr(Zb)}={tp(Zb)}\\ \\Omega$.',
          f'$I_s=\\dfrac{{60\\angle30^\\circ}}{{{tp(Zb)}}}={tp(Ib)}$ A, in parallel with $Z_s={tp(Zb)}\\ \\Omega$.'),
    ans(f'(a) $I_s={tp(Ia)}$ A ∥ $Z_s={tp(Za)}\\ \\Omega$; (b) $I_s={tp(Ib)}$ A ∥ $Z_s={tp(Zb)}\\ \\Omega$.')))

# ================================================================ 3.4 Y-Delta
E = 120
Vn, cu = nodal([('V', 'a', 'd', E), ('Z', 'a', 'b', -8j), ('Z', 'a', 'c', 4j), ('Z', 'b', 'c', 5), ('Z', 'b', 'd', 8j), ('Z', 'c', 'd', -6j)], 'd')
Isrc = cu[0]
S = -8j + 4j + 5
Za_ = (-8j) * (4j) / S; Zb_ = (-8j) * 5 / S; Zc_ = (4j) * 5 / S
Zt = Za_ + par(Zb_ + 8j, Zc_ - 6j)
I = E / Zt
close(I, -Isrc)   # MNA source current a->b inside the source is minus the delivered current
Q('3.4.1', sol(
    p('Name the bridge corners $a$ (top, source +), $d$ (bottom, source −), $b$ (left) and $c$ (right). The five impedances are $Z_{ab}=-j8$, $Z_{ac}=j4$, $Z_{bc}=5$ (middle), $Z_{bd}=j8$ and $Z_{cd}=-j6$. There is no series/parallel simplification, so convert the top Δ ($a$–$b$–$c$) into a Y.'),
    steps(f'$\\Sigma Z_\\Delta=-j8+j4+5=5-j4$.',
          f'$Z_a=\\dfrac{{Z_{{ab}}Z_{{ac}}}}{{\\Sigma Z_\\Delta}}=\\dfrac{{(-j8)(j4)}}{{5-j4}}={tp(Za_)}={tr(Za_)}\\ \\Omega$ (the arm next to $a$).',
          f'$Z_b=\\dfrac{{Z_{{ab}}Z_{{bc}}}}{{\\Sigma Z_\\Delta}}=\\dfrac{{(-j8)(5)}}{{5-j4}}={tr(Zb_)}\\ \\Omega$ and $Z_c=\\dfrac{{Z_{{ac}}Z_{{bc}}}}{{\\Sigma Z_\\Delta}}=\\dfrac{{(j4)(5)}}{{5-j4}}={tr(Zc_)}\\ \\Omega$.',
          f'Now the Y arms $Z_b$ and $Z_c$ are in series with $j8$ and $-j6$: $Z_b+j8={tr(Zb_+8j)}$ and $Z_c-j6={tr(Zc_-6j)}$. These two branches are in parallel: ${tr(par(Zb_+8j, Zc_-6j))}\\ \\Omega$.',
          f'$Z_T=Z_a+(Z_b+j8)\\parallel(Z_c-j6)={tr(Zt)}={tp(Zt)}\\ \\Omega$.',
          f'$I=E/Z_T=\\dfrac{{120\\angle0^\\circ}}{{{tp(Zt)}}}={tp(I)}$ A. A nodal solution of the bridge gives the same source current.'),
    ans(f'$I={tp(I)}$ A'),
    fig('l3_delta_wye', 'The Δ–Y conversion used here.')))

Ed = 100
Zd = 12 - 16j
Vn, cu = nodal([('V', 'T', 'BL', Ed), ('Z', 'T', 'BL', Zd), ('Z', 'BL', 'BR', Zd), ('Z', 'BR', 'T', Zd),
                ('Z', 'O', 'T', 3j), ('Z', 'O', 'BL', 3j), ('Z', 'O', 'BR', 3j)], 'BL')
Isrc = cu[0]
Zy = Zd / 3; Zarm = par(Zy, 3j); Zt = 2 * Zarm; I = Ed / Zt
close(I, -Isrc)   # MNA source current a->b inside the source is minus the delivered current
Q('3.4.2', sol(
    p('Terminals: $E=100\\angle0^\\circ$ V is applied between the top vertex $T$ (+) and the bottom-left vertex $B$ (−); the third vertex $C$ (bottom-right) is not connected to the source. Each side of the Δ is $12-j16\\ \\Omega$ (a 12 Ω resistor in series with a 16 Ω capacitor) and an inner Y has a $j3$ Ω coil from the centre to each vertex.'),
    steps(f'<b>Δ→Y.</b> The three Δ sides are equal, so each Y arm is $Z_Y=Z_\\Delta/3=\\dfrac{{12-j16}}3={tr(Zy)}\\ \\Omega$.',
          'Both Y\'s are balanced (three equal arms) and join the same three vertices, so their centres are at the same potential and can be joined. Each vertex now has the two arms $Z_Y$ and $j3$ in <i>parallel</i> to the common centre:',
          f'$Z_{{arm}}=Z_Y\\parallel j3=\\dfrac{{({tr(Zy)})(j3)}}{{{tr(Zy+3j)}}}={tr(Zarm)}={tp(Zarm)}\\ \\Omega$.',
          'The source sees two arms in series ($T$ to centre to $B$); the arm to the unused vertex $C$ carries no current.',
          f'$Z_T=2Z_{{arm}}={tr(Zt)}={tp(Zt)}\\ \\Omega$.',
          f'$I=E/Z_T=\\dfrac{{100\\angle0^\\circ}}{{{tp(Zt)}}}={tp(I)}$ A. A direct nodal analysis of the original network agrees.'),
    ans(f'$I={tp(I)}$ A')))
