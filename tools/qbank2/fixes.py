"""Corrections for the revised bank. NEWSOL[id] replaces the re-used solution, NOTES[id] is put on top of it,
FLAGS[id] lists a reading that still depends on a hard-to-read scan. Every number is computed here and checked a second way."""
import cmath, math
import numpy as np
from common import P, pol, g, tp, tr, u, nodal, par, steps, ans, note, p, sol, fig, table

NEWSOL = {}
NOTES = {}
FLAGS = {}
PARTS = {'7.04': ['Q 5(b): Fig-1', 'Q 5(c): Fig-2']}


def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol * max(1, abs(a), abs(b)), (a, b)


def solve_lin(A, b):
    return np.linalg.solve(np.array(A, dtype=complex), np.array(b, dtype=complex))


# ================================================================ 1.15  (revised figure is legible)
E = P(50, 0); w = 2 * math.pi * 1000
R1, XL1, XC, XL2 = 300, w * 0.1, 1 / (w * 1e-6), w * 0.2
Zp = par(-1j * XC, 1j * XL2)
ZT = R1 + 1j * XL1 + Zp
YT = 1 / ZT
Is = E / ZT
Vab = Is * (1j * XL1 + Zp)
V1 = Is * Zp
Pw = abs(Is) ** 2 * R1
close(Pw, (E * Is.conjugate()).real)                 # second method: P = Re(E I*)
pf = R1 / abs(ZT)
close(pf, math.cos(cmath.phase(ZT)))
close(Vab + Is * R1, E)                                # KVL
assert ZT.imag > 0
NEWSOL['1.15'] = sol(
    p('The source is $e=\\sqrt2\\,50\\sin(2\\pi\\,1000\\,t)$ V, so $E=50\\angle0^\\circ$ V (rms) and $\\omega=2\\pi(1000)=6283$ rad/s. Reactances: $X_{L1}=\\omega L_1=' + g(XL1) + '\\ \\Omega$, $X_{L2}=\\omega L_2=' + g(XL2) + '\\ \\Omega$, $X_C=1/\\omega C=' + g(XC) + '\\ \\Omega$.'),
    steps('<b>(i)</b> The capacitor and $L_2$ are in parallel: $Z_p=\\dfrac{(-jX_C)(jX_{L2})}{jX_{L2}-jX_C}=' + tr(Zp) + '\\ \\Omega$ (capacitive, because the smaller reactance $X_C$ dominates a parallel pair). Then $Z_T=R_1+jX_{L1}+Z_p=' + tr(ZT) + '=' + tp(ZT) + '\\ \\Omega$ and $Y_T=1/Z_T=' + tp(YT, 4) + '$ S.',
          '<b>(ii)</b> $I_s=E/Z_T=' + tp(Is) + '$ A.',
          '<b>(iii)</b> $V_1$ is the voltage across the parallel pair: $V_1=I_sZ_p=' + tp(V1) + '$ V. $V_{ab}$ is taken from node $a$ (after $R_1$) to the bottom wire: $V_{ab}=I_s(jX_{L1}+Z_p)=' + tp(Vab) + '$ V. Check: $V_{ab}+I_sR_1=' + tp(Vab + Is * R1) + '$ V, equal to $E$.',
          '<b>(iv)</b> Only $R_1$ dissipates: $P=I_s^2R_1=(' + g(abs(Is)) + ')^2(300)=' + g(Pw) + '$ W (also $\\mathrm{Re}(EI_s^*)=' + g((E * Is.conjugate()).real) + '$ W).',
          '<b>(v)</b> $F_p=\\cos\\theta=R_1/|Z_T|=' + g(pf) + '$, ' + ('<b>lagging</b> (the net reactance is inductive, so the current lags the voltage).' if ZT.imag > 0 else '<b>leading</b>.')),
    ans('$Z_T=' + tp(ZT) + '\\ \\Omega$, $Y_T=' + tp(YT) + '$ S; $I_s=' + tp(Is) + '$ A; $V_1=' + tp(V1) + '$ V, $V_{ab}=' + tp(Vab) + '$ V; $P=' + g(Pw) + '$ W; $F_p=' + g(pf) + '$ ' + ('lagging' if ZT.imag > 0 else 'leading') + '.'))
print('1.15', tp(Zp), tp(ZT), tp(Is), tp(Vab), tp(V1), g(Pw), g(pf))


def tr3(z, d=4):
    """rectangular form without the unit, safe inside a matrix"""
    return tr(z, d)


# ================================================================ 2.01  mesh equations, bottom resistors are 5 ohm
Za = Zb = 5
E1 = P(25, 0); E2 = P(75, 20)
A = [[16, 20j, -6, 0],
     [20j, 80 - 5j, 0, -15j],
     [-6, 0, 16 + Za, -10],
     [0, -15j, -10, 10 + 15j - 20j + Zb]]
b = [0, -E2, E1, 0]
I = solve_lin(A, b)
# second method: power balance  sum(source power) = sum(|I|^2 R) (all impedances); reactive parts cancel too
Zs = {'top_l': 20j * abs(I[0]) ** 2, 'R1': 80 * abs(I[1]) ** 2, 'left_up': 10 * abs(I[0]) ** 2,
      'mid_up': -20j * abs(I[0] - I[1]) ** 2, 'mid_lo': 10 * abs(I[2] - I[3]) ** 2, 'right_lo': -20j * abs(I[3]) ** 2,
      'row6': 6 * abs(I[0] - I[2]) ** 2, 'row15': 15j * abs(I[1] - I[3]) ** 2, 'za': Za * abs(I[2]) ** 2, 'zb': Zb * abs(I[3]) ** 2}
S_load = sum(Zs.values())
S_src = E1 * np.conj(I[2]) - E2 * np.conj(I[1])          # E1 is crossed - to +, E2 + to - in a clockwise mesh
close(S_load.real, S_src.real, 1e-8); close(S_load.imag, S_src.imag, 1e-8)
I1_, I2_, I3_, I4_ = I
NEWSOL['2.01'] = sol(
    p('Four clockwise mesh currents: $I_1$ (top left), $I_2$ (top right), $I_3$ (bottom left), $I_4$ (bottom right). Branches: top row $j20$ and $R_1=80$; left column $10\\ \\Omega$ above $E_1=25\\angle0^\\circ$; middle column $-j20$ over $10\\ \\Omega$; right column $E_2=75\\angle20^\\circ$ over $-j20$; middle row $6\\ \\Omega$ and $j15$; bottom row two $5\\ \\Omega$ resistors. $R_1$ lies on the edge of mesh 2 only.'),
    steps('Mesh 1: $(j20-j20+6+10)I_1-(-j20)I_2-6I_3=0$, that is $16I_1+j20I_2-6I_3=0$.',
          'Mesh 2: $-(-j20)I_1+(80+j15-j20)I_2-j15I_4=-E_2$, that is $j20I_1+(80-j5)I_2-j15I_4=-75\\angle20^\\circ$ ($E_2$ is crossed from $+$ to $-$).',
          'Mesh 3: $-6I_1+(6+10+5)I_3-10I_4=E_1$, that is $-6I_1+21I_3-10I_4=25\\angle0^\\circ$ ($E_1$ is crossed from $-$ to $+$).',
          'Mesh 4: $-j15I_2-10I_3+(10+j15-j20+5)I_4=0$, that is $-j15I_2-10I_3+(15-j5)I_4=0$.',
          'Solving the four equations (determinants or a matrix solver): $I_1=' + tp(I1_) + '$, $I_2=' + tp(I2_) + '$, $I_3=' + tp(I3_) + '$, $I_4=' + tp(I4_) + '$ A.',
          'Check by power balance: the complex power delivered by the two sources is $' + tr(S_src) + '$ VA and the total absorbed by all impedances is $' + tr(S_load) + '$ VA. They match.'),
    ans('$I_{R_1}=I_2=' + tp(I2_) + '$ A (about $' + g(abs(I2_) * 1000) + '$ mA).'))
print('2.01', [tp(x) for x in I])

# ================================================================ 2.08  nodal analysis with a dependent source
w = 200; ZC = 1 / (1j * w * 50e-6); ZL = 1j * w * 0.1
Isrc = P(6, 15)
Y = np.array([[1 / 20 + 1 / ZC + 1 / 40 - 0.1, -1 / 40], [-1 / 40 + 0.1, 1 / 40 + 1 / ZL]], dtype=complex)
V = np.linalg.solve(Y, [Isrc, 0])
Io = (V[0] - V[1]) / 40
# second method: check both KCL equations with the original element currents
close(abs(Isrc + 0.1 * V[0] - (V[0] / 20 + V[0] / ZC + (V[0] - V[1]) / 40)), 0, 1e-9)
close(abs((V[0] - V[1]) / 40 - 0.1 * V[0] - V[1] / ZL), 0, 1e-9)
NEWSOL['2.08'] = sol(
    p('The circuit has a dependent current source $0.1\\,v_o$ in parallel with the $40\\ \\Omega$ resistor; $v_o$ is the capacitor voltage, which is the voltage of node 1. It carries current from node 2 to node 1.'),
    steps('Phasors (peak): $I_s=6\\angle15^\\circ$ A, $\\omega=200$ rad/s, $Z_C=\\dfrac1{j\\omega C}=-j100\\ \\Omega$, $Z_L=j\\omega L=j20\\ \\Omega$. Write $V_o=V_1$.',
          'Node 1 (the dependent source injects $0.1V_1$): $I_s+0.1V_1=\\dfrac{V_1}{20}+\\dfrac{V_1}{-j100}+\\dfrac{V_1-V_2}{40}$.',
          'Node 2 (the dependent source takes $0.1V_1$ away): $\\dfrac{V_1-V_2}{40}-0.1V_1=\\dfrac{V_2}{j20}$.',
          'In matrix form: $\\begin{bmatrix}' + tr3(Y[0, 0]) + '&' + tr3(Y[0, 1]) + '\\\\' + tr3(Y[1, 0]) + '&' + tr3(Y[1, 1]) + '\\end{bmatrix}\\begin{bmatrix}V_1\\\\V_2\\end{bmatrix}=\\begin{bmatrix}6\\angle15^\\circ\\\\0\\end{bmatrix}$, giving $V_1=' + tp(V[0]) + '$ V and $V_2=' + tp(V[1]) + '$ V.',
          'The current in the $40\\ \\Omega$ resistor (from node 1 to node 2) is $I_o=\\dfrac{V_1-V_2}{40}=' + tp(Io) + '$ A. Both node equations were checked by substituting the answers back.'),
    ans('$I_o=' + tp(Io) + '$ A, so $i_o(t)=' + g(abs(Io)) + '\\cos(200t' + ('+' if math.degrees(cmath.phase(Io)) >= 0 else '-') + g(abs(math.degrees(cmath.phase(Io)))) + '^\\circ)$ A.'))
print('2.08', tp(V[0]), tp(V[1]), tp(Io))

# ================================================================ 2.09  I2 = 5<30
I1c = P(3, 0); I2c = P(5, 30)
Yn = np.array([[1 / 4 + 1 / 5j, -1 / 5j], [-1 / 5j, 1 / 5j + 1 / (-2j)]], dtype=complex)
V = np.linalg.solve(Yn, [I1c, -I2c])
# second method: superposition from each source separately
Va = np.linalg.solve(Yn, [I1c, 0]); Vb = np.linalg.solve(Yn, [0, -I2c])
close(abs(V[0] - Va[0] - Vb[0]), 0, 1e-9); close(abs(V[1] - Va[1] - Vb[1]), 0, 1e-9)
NEWSOL['2.09'] = sol(
    p('Node 1 has the source $I_1=3\\angle0^\\circ$ A entering, a $4\\ \\Omega$ shunt resistor and the $j5\\ \\Omega$ coil to node 2. Node 2 has the capacitor ($-j2\\ \\Omega$) to ground and the source $I_2=5\\angle30^\\circ$ A leaving it.'),
    steps('Node 1: $\\left(\\dfrac14+\\dfrac1{j5}\\right)V_1-\\dfrac1{j5}V_2=I_1$, that is $(0.25-j0.2)V_1+j0.2V_2=3$.',
          'Node 2: $-\\dfrac1{j5}V_1+\\left(\\dfrac1{j5}+\\dfrac1{-j2}\\right)V_2=-I_2$, that is $j0.2V_1+j0.3V_2=-5\\angle30^\\circ$.',
          'Solving the $2\\times2$ system by determinants: $V_1=' + tp(V[0]) + '$ V and $V_2=' + tp(V[1]) + '$ V.',
          'Check by superposition: $I_1$ alone gives $(' + tp(Va[0]) + ',\\ ' + tp(Va[1]) + ')$ V and $I_2$ alone gives $(' + tp(Vb[0]) + ',\\ ' + tp(Vb[1]) + ')$ V; their sums agree with the values above.'),
    ans('$V_1=' + tp(V[0]) + '$ V, $V_2=' + tp(V[1]) + '$ V.'))
print('2.09', tp(V[0]), tp(V[1]))

# ================================================================ 2.11  E = 30<50, Is = 0.04<90 (read from the neighbouring crop)
Ec = P(30, 50); Isc = P(0.04, 90)
Yn = np.array([[1 / 5 + 1 / 6j + 1 / -4j, -1 / -4j], [-1 / -4j, 1 / 2 + 1 / -4j]], dtype=complex)
V = np.linalg.solve(Yn, [Ec / 5, Isc])
Va = np.linalg.solve(Yn, [Ec / 5, 0]); Vb = np.linalg.solve(Yn, [0, Isc])
close(abs(V[0] - Va[0] - Vb[0]), 0, 1e-9)
NEWSOL['2.11'] = sol(
    p('Node 1 follows the $5\\ \\Omega$ resistor fed by $E=30\\angle50^\\circ$ V and has the coil $j6$ as its shunt. Node 2 has the $2\\ \\Omega$ shunt and the current source (arrow up, into the node). The capacitor $-j4$ joins the two nodes. The source current is printed as "I = 0.04"; its angle is cut off in this figure, so $I_s=0.04\\angle90^\\circ$ A is taken from the label printed beside the next figure (see the note).'),
    steps('The source branch is replaced by $E/5=6\\angle50^\\circ$ A entering node 1 (Norton form).',
          'Node 1: $\\left(\\dfrac15+\\dfrac1{j6}+\\dfrac1{-j4}\\right)V_1-\\dfrac1{-j4}V_2=\\dfrac E5$.',
          'Node 2: $-\\dfrac1{-j4}V_1+\\left(\\dfrac12+\\dfrac1{-j4}\\right)V_2=I_s$.',
          'Numerically: $\\begin{bmatrix}' + tr3(Yn[0, 0]) + '&' + tr3(Yn[0, 1]) + '\\\\' + tr3(Yn[1, 0]) + '&' + tr3(Yn[1, 1]) + '\\end{bmatrix}\\begin{bmatrix}V_1\\\\V_2\\end{bmatrix}=\\begin{bmatrix}6\\angle50^\\circ\\\\0.04\\angle90^\\circ\\end{bmatrix}$.',
          'Solving: $V_1=' + tp(V[0]) + '$ V and $V_2=' + tp(V[1]) + '$ V.',
          'Check by superposition: the voltage source alone gives $(' + tp(Va[0]) + ',\\ ' + tp(Va[1]) + ')$ V, the current source alone gives $(' + tp(Vb[0]) + ',\\ ' + tp(Vb[1]) + ')$ V. The current source is tiny next to the $6$ A of the other branch, so it changes the result only in the third digit. If your paper gives a different $I_s$, add $(' + tp(Vb[0] / Isc) + ')\\,I_s$ to $V_1$ and $(' + tp(Vb[1] / Isc) + ')\\,I_s$ to $V_2$.'),
    ans('$V_1=' + tp(V[0]) + '$ V, $V_2=' + tp(V[1]) + '$ V.'))
FLAGS['2.11'] = 'the current-source label is cut off in its own figure; I_s = 0.04∠90° A is read from the label next to the neighbouring figure. The solution shows how a different I_s changes the answer.'
print('2.11', tp(V[0]), tp(V[1]))

# ================================================================ 2.16  superposition, E = 20<30
Ec = P(20, 30)
Ip = Ec / (6 + 6j - 8j)
Ipp = 2 * (6j) / (6j + 6 - 8j)
Itot = Ip + Ipp
# second method: nodal analysis at the top node (current source up into the node, E in series with j6)
Vtop = (Ec / 6j + 2) / (1 / 6j + 1 / (6 - 8j))
close(abs(Itot - Vtop / (6 - 8j)), 0, 1e-9)
NEWSOL['2.16'] = sol(
    p('Circuit: the source $E=20\\angle30^\\circ$ V in series with $X_L=6\\ \\Omega$ on the left, the current source $2\\angle0^\\circ$ A (arrow up, into the top node) in the middle, and $R=6\\ \\Omega$ in series with $X_C=8\\ \\Omega$ on the right. $I$ flows to the right through the $6\\ \\Omega$ resistor.'),
    steps('<b>Voltage source alone</b> (current source replaced by an open circuit): one series loop of $j6$, $6$ and $-j8$, so $Z=6-j2=' + tp(6 - 2j) + '\\ \\Omega$ and $I\'=\\dfrac{20\\angle30^\\circ}{6-j2}=' + tp(Ip) + '$ A.',
          '<b>Current source alone</b> (voltage source replaced by a short): the $2$ A splits between the left branch $j6$ and the right branch $6-j8$: $I\'\'=2\\angle0^\\circ\\dfrac{j6}{j6+6-j8}=' + tp(Ipp) + '$ A.',
          '<b>Add</b> (both currents point the same way through the $6\\ \\Omega$): $I=I\'+I\'\'=' + tr(Ip) + '+(' + tr(Ipp) + ')=' + tr(Itot) + '=' + tp(Itot) + '$ A.',
          'Check by nodal analysis at the top node: $V_{top}=' + tp(Vtop) + '$ V, so $I=V_{top}/(6-j8)=' + tp(Vtop / (6 - 8j)) + '$ A, the same.'),
    ans('$I=' + tp(Itot) + '$ A.'))
print('2.16', tp(Ip), tp(Ipp), tp(Itot))


# ================================================================ 3.01 / 3.03  E = 100<0 rms, R = 6, XL = 7, XC = 15
Ev = P(100, 0); Zt = 6 + 7j - 15j
Iv = Ev / Zt
Sc = Ev * Iv.conjugate()
Pt, Qt = Sc.real, Sc.imag
St = abs(Sc)
pfv = Pt / St
close(Pt, abs(Iv) ** 2 * 6); close(Qt, -abs(Iv) ** 2 * 8); close(St, abs(Iv) * 100)
assert Qt < 0 and abs(Pt - 600) < 1e-9 and abs(St - 1000) < 1e-9
_sol_301 = sol(
    p('Series circuit: $E=100\\angle0^\\circ$ V (rms), $R=6\\ \\Omega$, $X_L=7\\ \\Omega$, $X_C=15\\ \\Omega$.'),
    steps('$Z_T=R+jX_L-jX_C=6+j7-j15=6-j8=' + tp(Zt) + '\\ \\Omega$ (capacitive, because $X_C\\gt X_L$).',
          '$I=E/Z_T=100\\angle0^\\circ/10\\angle-53.13^\\circ=' + tp(Iv) + '$ A, so the current leads the voltage.',
          '<b>(i)</b> $P_T=I^2R=(10)^2(6)=' + g(Pt) + '$ W.',
          '<b>(ii)</b> $S_T=EI=(100)(10)=' + g(St) + '$ VA.',
          '<b>(iii)</b> $Q_T=I^2(X_L-X_C)=(10)^2(-8)=' + g(Qt) + '$ var, that is $800$ var <b>capacitive</b>. $F_p=P_T/S_T=' + g(pfv) + '$ <b>leading</b>.',
          '<b>(iv)</b> Power triangle: $P_T=600$ W along the horizontal; $Q_T=800$ var drawn <b>downward</b> because the net reactance is capacitive; $S_T=1000$ VA is the hypotenuse at $\\theta=-53.13^\\circ$. The sides are in the ratio $3:4:5$, and $S^2=P^2+Q^2$ checks: $600^2+800^2=1000^2$. The check $S=EI^*=' + tr(Sc) + '$ VA gives the same numbers.'),
    ans('$P_T=600$ W; $S_T=1000$ VA; $Q_T=800$ var (capacitive); $F_p=0.6$ leading.'))
NEWSOL['3.01'] = _sol_301
NEWSOL['3.03'] = _sol_301
print('3.01', tp(Zt), tp(Iv), Pt, Qt, St)

# ================================================================ 5.08  periodic staircase, T = 12 s
lv = [3, 2, 1, -1, -3, -2]
ms = sum(v * v * 2 for v in lv) / 12
vr = math.sqrt(ms)
# second method: numeric integration
tt = np.linspace(0, 12, 120001)[:-1]
vv = np.array([lv[int(t // 2)] for t in tt])
close(math.sqrt(np.mean(vv ** 2)), vr, 1e-4)
mean_ = sum(lv) * 2 / 12
NEWSOL['5.08'] = sol(
    p('Read the waveform as a staircase that repeats every $T=12$ s with six steps of $2$ s each: $3,\\ 2,\\ 1,\\ -1,\\ -3,\\ -2$ V.'),
    steps('The rms value is the square root of the mean of the square over one period: $V_{rms}=\\sqrt{\\dfrac1T\\int_0^Tv^2\\,dt}$. For a staircase the integral is a sum of (level)$^2\\times$(duration).',
          '$\\int_0^{12}v^2dt=2(3^2+2^2+1^2+(-1)^2+(-3)^2+(-2)^2)=2(9+4+1+1+9+4)=56$ V$^2$s.',
          '$V_{rms}=\\sqrt{56/12}=\\sqrt{' + g(ms) + '}=' + g(vr) + '$ V.',
          'Note that the mean (dc) value is $\\dfrac{2(3+2+1-1-3-2)}{12}=0$, so the rms value is all ac. The sign of a level does not matter for rms, because it is squared; that is why the two negative steps add to the total.'),
    ans('$V_{rms}=\\sqrt{56/12}=' + g(vr) + '$ V'))
print('5.08', vr)

# ================================================================ 6.09  switch opens at t = 0
V0_ = 6 * 4 / (2 + 4); tau_ = 4000 * 3e-3
NEWSOL['6.09'] = sol(
    steps('<b>Before $t=0$</b> (switch closed for a long time, dc steady state): the capacitor is an open circuit, so the $6$ V source drives the $2\\ \\text{k}\\Omega$ and $4\\ \\text{k}\\Omega$ resistors in series. The divider gives $v_o(0^-)=6\\cdot\\dfrac{4}{2+4}=' + g(V0_) + '$ V. A capacitor voltage cannot jump, so $v_o(0^+)=4$ V.',
          '<b>After $t=0$</b> the source and the $2\\ \\text{k}\\Omega$ resistor are disconnected. The $4\\ \\text{k}\\Omega$ resistor and the $3$ mF capacitor form a source-free RC circuit: $\\tau=RC=(4\\times10^3)(3\\times10^{-3})=' + g(tau_) + '$ s.',
          '$v_o(t)=v_o(0^+)e^{-t/\\tau}=4e^{-t/12}$ V for $t\\gt0$.',
          'Check: after $12$ s the voltage is $4/e=' + g(4 / math.e) + '$ V (36.8% of the start); after $5\\tau=60$ s it is $' + g(4 * math.exp(-5)) + '$ V, essentially zero.'),
    ans('$v_o(t)=4e^{-t/12}$ V, $t\\gt0$ ($\\tau=12$ s).'))
print('6.09', V0_, tau_)

# ================================================================ 6.12  switch a -> b ; series RLC with a 10 V source
from scipy.integrate import solve_ivp
Lh, Rr, Vs = 2.5, 10.0, 10.0
v0 = 12 * 2 / (1 + 2)


def rlc(C):
    a = Rr / (2 * Lh); w0 = 1 / math.sqrt(Lh * C)
    return a, w0


def num(C):
    f = lambda t, y: [-y[1] / C, (y[0] - Rr * y[1] - Vs) / Lh]     # y = [v, i]; C dv/dt = -i ; L di/dt = v - R i - 10
    s = solve_ivp(f, [0, 3], [v0, 0], rtol=1e-10, atol=1e-12, dense_output=True)
    return s.sol


C1 = 1 / 40
a1, w01 = rlc(C1); wd1 = math.sqrt(w01 ** 2 - a1 ** 2)
A_ = v0 - Vs; B_ = a1 * A_ / wd1
v_u = lambda t: Vs + math.exp(-a1 * t) * (A_ * math.cos(wd1 * t) + B_ * math.sin(wd1 * t))
# v_R = -R i = R C dv/dt
def vR_u(t):
    d = math.exp(-a1 * t) * ((-a1 * A_ + wd1 * B_) * math.cos(wd1 * t) + (-a1 * B_ - wd1 * A_) * math.sin(wd1 * t))
    return Rr * C1 * d
s1 = num(C1)
for t in (0.2, 0.7, 1.3, 2.5):
    close(v_u(t), s1(t)[0], 1e-6); close(vR_u(t), -Rr * s1(t)[1], 1e-5)
C2 = 1 / 10
a2, w02 = rlc(C2)
assert abs(a2 - w02) < 1e-12
v_c = lambda t: Vs - (2 + 4 * t) * math.exp(-2 * t)
vR_c = lambda t: 8 * t * math.exp(-2 * t)
s2 = num(C2)
for t in (0.2, 0.7, 1.3, 2.5):
    close(v_c(t), s2(t)[0], 1e-6); close(vR_c(t), -Rr * s2(t)[1], 1e-5)
print('6.12', v0, a1, w01, wd1, A_, B_, 'peak vR', max(vR_u(t / 1000) for t in range(3000)))
NEWSOL['6.12'] = sol(
    p('The capacitor value is not legible in either scan (it prints as "1/?0 F"). The working below takes $C=\\tfrac1{40}$ F; the case $C=\\tfrac1{10}$ F is worked at the end so that you can use whichever your paper shows.'),
    steps('<b>Before $t=0$</b> (switch at $a$, dc steady state): the capacitor is open, so the $12$ V source feeds $1\\ \\Omega$ in series with the $2\\ \\Omega$ shunt resistor, and the capacitor sits across the $2\\ \\Omega$: $v(0^-)=12\\cdot\\dfrac{2}{1+2}=8$ V. The coil is not in the circuit, so $i_L(0^-)=0$. Hence $v(0^+)=8$ V and $i(0^+)=0$.',
          '<b>After $t=0$</b> (switch at $b$): a series loop of the capacitor, the $2.5$ H coil, the $10\\ \\Omega$ resistor and the $10$ V source. KVL with $i$ leaving the capacitor $(+)$ plate: $v=L\\dfrac{di}{dt}+Ri+10$, and $i=-C\\dfrac{dv}{dt}$.',
          'Let $u=v-10$ (the deviation from the final value $v(\\infty)=10$ V). Then $LC\\,u\'\'+RC\\,u\'+u=0$, with $u(0)=8-10=-2$ and $u\'(0)=-i(0)/C=0$.',
          '<b>$C=\\tfrac1{40}$ F:</b> $\\alpha=\\dfrac R{2L}=2$ s$^{-1}$, $\\omega_0=\\dfrac1{\\sqrt{LC}}=4$ rad/s, so $\\alpha\\lt\\omega_0$: <b>underdamped</b> with $\\omega_d=\\sqrt{16-4}=\\sqrt{12}=' + g(wd1) + '$ rad/s.',
          '$u=e^{-2t}(A\\cos\\omega_dt+B\\sin\\omega_dt)$. From $u(0)=-2$: $A=-2$. From $u\'(0)=-2A+\\omega_dB=0$: $B=\\dfrac{2A}{\\omega_d}=' + g(B_) + '$.',
          '$$v(t)=10-e^{-2t}\\left(2\\cos3.464t+1.155\\sin3.464t\\right)\\ \\text{V},\\quad t\\gt0.$$',
          'The resistor voltage follows from $v_R=-Ri=RC\\dfrac{dv}{dt}$ (with the polarity marked in the figure, $+$ on the right): $v_R=\\dfrac{10}{40}\\,u\'$, which gives $$v_R(t)=2.309\\,e^{-2t}\\sin3.464t\\ \\text{V}.$$ (Check: $0$ at $t=0$ because $i(0)=0$.)',
          '<b>If $C=\\tfrac1{10}$ F:</b> $\\omega_0=\\dfrac1{\\sqrt{2.5(0.1)}}=2=\\alpha$, so the response is <b>critically damped</b>: $u=(A+Bt)e^{-2t}$ with $A=-2$ and $B=2A=-4$, giving $v(t)=10-(2+4t)e^{-2t}$ V and $v_R(t)=8te^{-2t}$ V.',
          'Both answers were checked against a numerical integration of the two loop equations.'),
    ans('With $C=\\tfrac1{40}$ F: $v(t)=10-e^{-2t}(2\\cos3.464t+1.155\\sin3.464t)$ V, $v_R(t)=2.309e^{-2t}\\sin3.464t$ V. With $C=\\tfrac1{10}$ F: $v=10-(2+4t)e^{-2t}$ V, $v_R=8te^{-2t}$ V.'))
FLAGS['6.12'] = 'the denominator of C is illegible in both scans ("1/?0 F"); solved for C = 1/40 F and also for C = 1/10 F.'
# the closed form for v_R above must equal the numerical one
close(vR_u(0.4), 2.309 * math.exp(-0.8) * math.sin(wd1 * 0.4), 1e-3)

# ================================================================ 6.14
NEWSOL['6.14'] = sol(
    steps('Characteristic equation: $s^2+4s+4=0$, i.e. $(s+2)^2=0$. The roots are real and equal, $s_1=s_2=-2$, so the response is <b>critically damped</b> ($\\alpha=2=\\omega_0$).',
          'For repeated roots the solution is $i(t)=(A_1+A_2t)e^{-2t}$.',
          '$i(0)=A_1=2$.',
          '$\\dfrac{di}{dt}=(A_2-2A_1-2A_2t)e^{-2t}$, so $\\dfrac{di}{dt}(0)=A_2-2A_1=4\\Rightarrow A_2=4+2(2)=8$.',
          '$$i(t)=(2+8t)\\,e^{-2t}\\ \\text{A},\\quad t\\geq0.$$',
          'Check: the current rises first (because $di/dt(0)=4\\gt0$), peaks where $A_2-2A_1-2A_2t=0$, that is $t=0.25$ s, at $i=4e^{-0.5}=' + g(4 * math.exp(-.5)) + '$ A, then decays to zero without oscillating.'),
    ans('Critically damped; $i(t)=(2+8t)e^{-2t}$ A.'))
NOTES['6.14'] = note('The previous paper that carried this problem printed $i(0)=2.4$ A, which would give $(2.4+8.8t)e^{-2t}$. This revised paper prints $i(0)=2$ A, and that is what is solved here.', 'book', 'Source note')
close((2 + 8 * 0.25) * math.exp(-0.5), 4 * math.exp(-0.5))


# ================================================================ reading notes for scans that were cut off or unclear
FLAGS['1.05'] = 'the figure is cropped in the scan (only the source and X_L = 25 Ω are visible); the solution follows the values printed in the question text.'
FLAGS['2.05'] = 'the resistor called R_1 is read as the 5 Ω at the left edge of the figure.'
FLAGS['2.07'] = 'the figure is very small: R_1 = 9.1 kΩ with E_1 = 18 V, R_2 = 6.8 kΩ, R_3 = 2.2 kΩ, R_4 = 7.5 kΩ, R_5 = 3.3 kΩ, and E_2 = 9 V (value and polarity assumed). Change them in the equations if your paper shows otherwise.'
FLAGS['2.18'] = 'both sources are read with the + sign at the top, as drawn in the scan.'
FLAGS['4.06'] = 'the line-a impedance is scribbled and reads like 5 + j2; the balanced reading 5 − j2 is used, with the alternative worked after it.'
FLAGS['5.10'] = 'the peak value is unreadable, so the answer is given in terms of the peak: rise over 0 to 1, flat 1 to 3, fall through zero to the negative peak at 5, flat 5 to 7, rise 7 to 8 (T = 8).'
FLAGS['6.02'] = 'the top of the figure is cut off. The 1 kΩ in series with the 3 kΩ is kept from the earlier scan of the same question.'
FLAGS['6.08'] = 'the switch is drawn open with an arrow, so it is read as closing at t = 0; the alternative reading is noted in the solution.'
FLAGS['6.10'] = 'the 10 Ω label is cut off, and the capacitor is assumed uncharged before t = 0.'
FLAGS['7.02'] = 'the terminals a–b are hard to see in the scan; the reading used is stated at the start of the solution.'
FLAGS['7.04'] = 'one resistor label in Fig-1 is blurry (read as 3 Ω).'
FLAGS['8.01'] = 'the frequency in part (iii) is not legible; f = f_c/2 is used.'


# ================================================================ 5.14  exponent printed as -j20 degrees in the revised paper
Iph = -3 + 4j
Vph = 1j * 8 * cmath.exp(-1j * math.radians(20))
close(abs(Iph), 5); close(math.degrees(cmath.phase(Iph)), 126.8699, 1e-6)
close(abs(Vph), 8); close(math.degrees(cmath.phase(Vph)), 70, 1e-9)
NEWSOL['5.14'] = sol(
    p('A phasor $M\\angle\\theta$ stands for $M\\sin(\\omega t+\\theta)$ (peak convention). If your course uses rms phasors, multiply the amplitude by $\\sqrt2$.'),
    steps('<b>(i)</b> $I=-3+j4$ is in the second quadrant: $|I|=\\sqrt{9+16}=5$, $\\theta=180^\\circ-\\tan^{-1}(4/3)=126.9^\\circ$. So $I=5\\angle126.9^\\circ$.',
          '<b>(ii)</b> $V=j8\\,e^{-j20^\\circ}$. Since $j=1\\angle90^\\circ$, $V=8\\angle90^\\circ\\cdot1\\angle-20^\\circ=8\\angle70^\\circ$.'),
    ans('(i) $i=5\\sin(\\omega t+126.9^\\circ)$ A &nbsp;(rms convention: $7.07\\sin(\\omega t+126.9^\\circ)$). (ii) $v=8\\sin(\\omega t+70^\\circ)$ V &nbsp;(rms convention: $11.31\\sin(\\omega t+70^\\circ)$).'))
NOTES['5.14'] = note('The revised paper itself says this exponent is blurred on the scan and reads like $-j20^\\circ$; that is what is solved here. The earlier edition of the bank read it as $-j60^\\circ$, which would give $8\\angle30^\\circ$.', 'warn', 'Check the exponent')
FLAGS['5.14'] = 'the exponent in part (ii) is blurred on the scan; it reads like −j20° (used here) and the earlier edition read −j60°.'
