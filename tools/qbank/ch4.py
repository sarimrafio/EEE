import math
import numpy as np
from common import *
from ch3 import cf, close, solve

SQ2 = math.sqrt(2)

# ================================================================ 4.1 superposition
# 4.1.1  E value cut off
Zr = 6 - 2j      # 6 + j6 - j8 ... (left: j6 + E ; right: 6 - j8)
Zt_ = 6j + (6 - 8j)
def I411(E):
    V, cu = nodal([('V', 'e', '0', E), ('Z', 'e', 'N', 6j), ('I', '0', 'N', 2), ('Z', 'N', 'x', 6), ('Z', 'x', '0', -8j)], '0')
    return (V['N'] - V['x']) / 6
cE = 1 / Zr                     # I = cE*E + cI
cI = 2 * 6j / Zr
close(I411(0), cI); close(I411(20) - I411(0), 20 * cE)
Ex = 20
Q('4.1.1', sol(
    note('The value of the voltage source is cut off at the left edge of the scan (only "°" is visible). The answer is therefore given in terms of $E$, and then evaluated for an <b>assumed</b> $E=20\\angle0^\\circ$ V as an example. Put your value of $E$ into the last two lines.', 'warn', 'Missing data'),
    p('Circuit: source $E$ in series with $X_L=6\\ \\Omega$ on the left, the 2∠0° A current source in the middle (arrow up, into the top node), and $R=6\\ \\Omega$ in series with $X_C=8\\ \\Omega$ on the right. $I$ flows to the right through the 6 Ω resistor.'),
    steps('<b>Step 1: voltage source only</b> (the current source is replaced by an open circuit). The loop is $E$, $j6$, $6$ and $-j8$ in series: $Z=6+j6-j8=6-j2=6.325\\angle-18.43^\\circ\\ \\Omega$, so $I\'=\\dfrac{E}{6-j2}$.',
          '<b>Step 2: current source only</b> (the voltage source is replaced by a short). The 2 A splits between the left branch ($j6$) and the right branch ($6-j8$), which are in parallel across the source: current divider',
          f'$I\'\'=2\\angle0^\\circ\\cdot\\dfrac{{j6}}{{j6+6-j8}}=\\dfrac{{j12}}{{6-j2}}={tp(cI)}={tr(cI)}$ A.',
          f'<b>Step 3: add</b> (both currents are in the same direction through the 6 Ω): $I=I\'+I\'\'=\\dfrac{{E+j12}}{{6-j2}}={tp(cE)}\\,E+{tp(cI)}$ A.',
          f'Example $E=20\\angle0^\\circ$ V: $I\'={tp(20*cE)}$ A, $I\'\'={tp(cI)}$ A, so $I={tp(I411(Ex))}={tr(I411(Ex))}$ A. A direct nodal solution confirms this.'),
    ans(f'$I={tp(cE)}\\,E+{tp(cI)}$ A. For $E=20\\angle0^\\circ$ V (assumed): $I={tp(I411(Ex))}$ A.')),
    flag='4.1.1: the value of the voltage source is cut off in the scan; answer given in terms of E, with an assumed 20∠0° V example.')

# 4.1.2   (kOhm, mA, V)
def I412(Is, Eb):
    V, cu = nodal([('I', '0', 'N1', Is), ('Z', 'N1', '0', 2.2), ('Z', 'N1', 'N2', 3.3), ('Z', 'N2', 'b', 1.2), ('V', 'b', '0', Eb),
                   ('Z', 'N2', '0', 4.7)], '0')
    return (V['N1']).real / 2.2
Req = 3.3 + 1.2 * 4.7 / (1.2 + 4.7)
Ia = 5 * Req / (2.2 + Req)
Vn2 = (8 / 1.2) / (1 / 1.2 + 1 / 4.7 + 1 / 5.5)
Ib = Vn2 / 5.5
close(Ia, I412(5, 0)); close(Ib, I412(0, 8)); close(Ia + Ib, I412(5, 8))
Q('4.1.2', sol(
    p('Resistances in kΩ give currents in mA. Take the current through $R_1$ (2.2 kΩ) as positive when it flows down, as $I_1$ is drawn. The battery is taken with its + terminal at the top, pushing current up into the top node.'),
    steps(f'<b>5 mA source alone</b> (battery replaced by a short): the 1.2 kΩ and $R_3$ are both then to ground, $1.2\\parallel4.7={g(1.2*4.7/5.9)}$ kΩ. In series with $R_2$ this is $3.3+{g(1.2*4.7/5.9)}={g(Req)}$ kΩ in parallel with $R_1$.',
          f'Current divider: $I_1\'=5\\cdot\\dfrac{{{g(Req)}}}{{2.2+{g(Req)}}}={g(Ia)}$ mA (downward).',
          f'<b>8 V battery alone</b> (current source replaced by an open circuit): the node after $R_2$ is fed by the battery through 1.2 kΩ and loaded by $R_3$ (4.7 kΩ) and by $R_2+R_1=5.5$ kΩ to ground: $V_{{N2}}=\\dfrac{{8/1.2}}{{1/1.2+1/4.7+1/5.5}}={g(Vn2)}$ V.',
          f'$I_1\'\'=V_{{N2}}/(R_2+R_1)={g(Vn2)}/5.5={g(Ib)}$ mA (downward as well).',
          f'<b>Total:</b> $I_1=I_1\'+I_1\'\'={g(Ia)}+{g(Ib)}={g(Ia+Ib)}$ mA. A single nodal solution of the whole circuit gives the same value.'),
    ans(f'$I_1={g(Ia+Ib)}$ mA (downward through $R_1$)')))

# 4.1.3
w = 4
Vn, cu = nodal([('V', 'e', '0', 10), ('Z', 'e', 'N', 4), ('Z', 'N', '0', 1j * w), ('Z', 'N', '0', 2)], '0')
Iac = Vn['N'] / (1j * w)
Zpar = par(1j * w, 2); Itot = 10 / (4 + Zpar); Iac2 = Itot * 2 / (2 + 1j * w)
close(Iac, Iac2)
Idc = 8 / 2
Q('4.1.3', sol(
    note('The polarities of the two sources are not clearly visible. Both are taken with + at the top, so each drives current down through the inductor. The DC source and the AC source have different frequencies, so superposition must be done in two separate steps and the answers added in the <i>time</i> domain, never as phasors.', 'warn', 'Reading the figure'),
    steps('<b>DC source only</b> ($\\omega=0$, the AC source is shorted): the inductor $j\\omega L=0$ is a short circuit. The node above it is at 0 V, so the 4 Ω carries no current and all of the 8 V drives current through the 2 Ω into the inductor:',
          f'$I_{{dc}}=\\dfrac{{8}}{{2}}={g(Idc)}$ A.',
          f'<b>AC source only</b> ($10\\cos4t$, $\\omega=4$ rad/s, the DC source is shorted): $Z_L=j\\omega L=j4\\ \\Omega$. The 2 Ω and $j4$ are in parallel: $2\\parallel j4={tr(Zpar)}\\ \\Omega$.',
          f'$I_t=\\dfrac{{10\\angle0^\\circ}}{{4+{tr(Zpar)}}}={tp(Itot)}$ A, and the divider gives $I_{{ac}}=I_t\\dfrac{{2}}{{2+j4}}={tp(Iac)}$ A.',
          f'$i_{{ac}}(t)={g(abs(Iac))}\\cos(4t{pol(Iac)[1]:+.2f}^\\circ)$ A.',
          f'<b>Add in the time domain:</b> $i_o(t)=4+{g(abs(Iac))}\\cos(4t{pol(Iac)[1]:+.2f}^\\circ)$ A.'),
    ans(f'$i_o(t)=4+{g(abs(Iac))}\\cos(4t{pol(Iac)[1]:+.2f}^\\circ)$ A')),
    flag='4.1.3: source polarities are hard to see; both taken as + on top.')

# ================================================================ 4.2 Thevenin
Q('4.2.1', sol(
    p('<b>Thévenin\'s theorem.</b> Any two-terminal linear network containing independent sources and resistances can be replaced, as seen from its terminals, by one ideal voltage source $V_{Th}$ in series with one resistance $R_{Th}$.'),
    steps('$V_{Th}$ is the open-circuit voltage at the terminals with the load removed.',
          '$R_{Th}$ is the resistance seen into the terminals with all independent voltage sources replaced by short circuits and all independent current sources by open circuits.'),
    ans('$I_L=\\dfrac{V_{Th}}{R_{Th}+R_L}$')))

Q('4.2.2', sol(
    p('<b>Statement (AC).</b> Any linear two-terminal AC network that contains independent sinusoidal sources (all of the same frequency) and linear impedances can be replaced, at that frequency, by a single phasor voltage source $E_{Th}$ in series with a single impedance $Z_{Th}$. The equivalent behaves identically at the terminals for any load connected there.'),
    steps('Identify the load (or the two terminals $a$–$b$) and remove it from the network.',
          'Find $Z_{Th}$: set every independent voltage source to zero (short circuit) and every independent current source to zero (open circuit), then find the impedance looking into $a$–$b$ using series/parallel combinations (or Δ–Y).',
          'Find $E_{Th}$: with the terminals open, find the open-circuit phasor voltage $V_{ab}$ by any method (voltage divider, mesh, nodal or superposition).',
          'Draw the equivalent: $E_{Th}$ in series with $Z_{Th}$, reconnect the load $Z_L$ and find $I_L=\\dfrac{E_{Th}}{Z_{Th}+Z_L}$ and $V_L=I_LZ_L$.'),
    p('<b>Three applications.</b>'),
    steps('Load analysis: finding the current, voltage or power of one changing load (for example different speakers, antennas or motor loads) without re-solving the whole network each time.',
          'Maximum power transfer: $Z_L=Z_{Th}^*$ gives $P_{max}=|E_{Th}|^2/(4R_{Th})$, used in matching amplifiers, antennas and filters.',
          'Simplifying a large network or a power-system bus into a source and an impedance, for example to study the effect of a fault or of adding a load (the short-circuit level is $E_{Th}/Z_{Th}$).'),
    fig('l4_thev_steps', 'Lecture example (different values) showing the same Thévenin steps.')))

# 4.2.3
Vth = 12 * 7 / (3 + 2 + 7); Rth = 3 + 3 + par(5, 7)
Q('4.2.3', sol(
    note('The top-left resistor is hard to read in the scan and is taken as 3 Ω. If your paper reads differently, only the numbers 3 and $3+2$ below change.', 'book', 'Reading the figure'),
    steps('<b>$V_{Th}$.</b> With the output terminals open, no current flows in the two right-hand 3 Ω resistors, so $V_{Th}$ is the voltage across the 7 Ω resistor. The 1 Ω resistor is directly across the ideal 12 V source, so it only loads the source and changes nothing else. The 3 Ω + 2 Ω ($=5\\ \\Omega$) in series with 7 Ω form a divider across 12 V:',
          f'$V_{{Th}}=12\\cdot\\dfrac{{7}}{{3+2+7}}={g(Vth)}$ V.',
          '<b>$R_{Th}$.</b> Replace the ideal 12 V source by a short (which also removes the 1 Ω). The 3 Ω and 2 Ω now form a loop through the short, so $5\\ \\Omega$ appears in parallel with the 7 Ω. Then add the two output resistors:',
          f'$R_{{Th}}=3+3+(5\\parallel7)=6+\\dfrac{{35}}{{12}}={g(Rth)}\\ \\Omega$.'),
    ans(f'$V_{{Th}}={g(Vth)}$ V, $R_{{Th}}={g(Rth)}\\ \\Omega$')))

# 4.2.4
Vn, cu = nodal([('V', 'e', '0', 120), ('Z', 'e', 'A', 4), ('Z', 'A', '0', 4), ('Z', 'A', 'B', 8), ('Z', 'B', '0', 10), ('Z', 'B', '0', 5)], '0')
IL_dir = Vn['B'].real / 5
VA = 120 * par(4, 18) / (4 + par(4, 18)); Vth = VA * 10 / 18; Rth = par(10, 8 + par(4, 4)); IL = Vth / (Rth + 5)
close(IL, IL_dir)
Q('4.2.4', sol(
    steps('Remove $R_L=5\\ \\Omega$ (the right-hand branch).',
          f'<b>$R_{{Th}}$:</b> short the 120 V source. The two 4 Ω resistors are in parallel: $4\\parallel4=2\\ \\Omega$. In series with the 8 Ω: $10\\ \\Omega$. In parallel with the 10 Ω shunt: $R_{{Th}}=10\\parallel10={g(Rth)}\\ \\Omega$.',
          f'<b>$V_{{Th}}$:</b> with $R_L$ open, the part to the right of the middle node is $8+10=18\\ \\Omega$. $4\\parallel18={g(par(4,18))}\\ \\Omega$, so the middle node is at $V_A=120\\dfrac{{{g(par(4,18))}}}{{4+{g(par(4,18))}}}={g(VA)}$ V. Divider across the 10 Ω: $V_{{Th}}=V_A\\dfrac{{10}}{{8+10}}={g(Vth)}$ V.',
          f'<b>Load current:</b> $I_L=\\dfrac{{V_{{Th}}}}{{R_{{Th}}+R_L}}=\\dfrac{{{g(Vth)}}}{{{g(Rth)}+5}}={g(IL)}$ A. Solving the original network directly gives the same.'),
    ans(f'$I_L={g(IL)}$ A, with $V_{{Th}}={g(Vth)}$ V and $R_{{Th}}={g(Rth)}\\ \\Omega$')))

# 4.2.5
Vn, cu = nodal([('V', 'e', '0', 120), ('Z', 'e', '1', 10), ('Z', '1', '0', 8j), ('Z', '1', '2', -8j), ('I', '0', '2', P(0.5, 60))], '0')
Eth = Vn['2']
Zth = -8j + par(10, 8j)
# independent check by superposition
Ea = 120 * 8j / (10 + 8j)           # open circuit node 1 voltage from E alone (no current through XC)
Eb = P(0.5, 60) * (par(10, 8j) - 8j)
close(Eth, Ea + Eb)
Q('4.2.5', sol(
    steps(f'<b>$Z_{{Th}}$:</b> short the 120 V source and open the current source. Looking in from $a$, you meet the capacitor $-j8$ in series with ($R=10$ in parallel with $X_L=j8$): $10\\parallel j8={tr(par(10,8j))}\\ \\Omega$, so $Z_{{Th}}={tr(Zth)}={tp(Zth)}\\ \\Omega$.',
          f'<b>$E_{{Th}}$ by superposition</b> (terminals open, so the capacitor carries no current from the voltage source):',
          f'(a) 120 V source alone: $V_1=120\\dfrac{{j8}}{{10+j8}}={tp(Ea)}$ V, and the open terminal sits at the same voltage.',
          f'(b) Current source alone (voltage source shorted): its 0.5∠60° A is injected into the open terminal $a$ and can only return to ground through the capacitor and $10\\parallel j8$, so $E_{{Th}}\'\'=I\\,Z_{{Th}}=0.5\\angle60^\\circ\\cdot{tp(Zth)}={tp(Eb)}$ V.',
          f'Sum: $E_{{Th}}={tp(Ea)}+{tp(Eb)}={tp(Eth)}$ V. A direct nodal solution gives the same.'),
    ans(f'$Z_{{Th}}={tp(Zth)}\\ \\Omega$, $E_{{Th}}={tp(Eth)}$ V')))

# 4.2.6
Zth = par(8j, -2j); Eth = 10 * (-2j) / (8j - 2j)
Q('4.2.6', sol(
    steps(f'<b>$Z_{{Th}}$:</b> short the source. Looking back from the terminals across $R$, the capacitor $-j2$ and the coil $j8$ (now returned to ground through the short) are in parallel: $Z_{{Th}}=\\dfrac{{(j8)(-j2)}}{{j8-j2}}=\\dfrac{{16}}{{j6}}={tr(Zth)}={tp(Zth)}\\ \\Omega$.',
          f'<b>$E_{{Th}}$:</b> with $R$ removed, no current flows out of the terminals. The coil and capacitor form a voltage divider on the source: $E_{{Th}}=10\\angle0^\\circ\\dfrac{{-j2}}{{j8-j2}}=10\\cdot\\dfrac{{-j2}}{{j6}}={tp(Eth)}$ V.',
          'The equivalent is $E_{Th}=3.333\\angle180^\\circ$ V in series with $Z_{Th}=2.667\\angle-90^\\circ\\ \\Omega$ (a capacitive $2.667\\ \\Omega$), with the load $R$ connected across it.'),
    ans(f'$Z_{{Th}}={tp(Zth)}\\ \\Omega$, $E_{{Th}}={tp(Eth)}$ V')))

# 4.2.7
Zth = par(20 + 20j, 68); Eth = 0.1 * Zth
Q('4.2.7', sol(
    p('The capacitor $X_C=32\\ \\Omega$ is the element between $a$ and $b$, so it is removed. What is left: the current source feeding the top node, the $R_1+jX_L$ branch ($20+j20$), and $R_2=68\\ \\Omega$, all in parallel to ground; terminal $a$ is the top node and $b$ is ground.'),
    steps(f'<b>$Z_{{Th}}$:</b> open the current source. $Z_{{Th}}=(20+j20)\\parallel68=\\dfrac{{(20+j20)(68)}}{{88+j20}}={tr(Zth)}={tp(Zth)}\\ \\Omega$.',
          f'<b>$E_{{Th}}$:</b> with $a$–$b$ open, all 0.1∠0° A flows through $Z_{{Th}}$: $E_{{Th}}=I\\,Z_{{Th}}=0.1\\angle0^\\circ\\cdot{tp(Zth)}={tp(Eth)}$ V.'),
    ans(f'$Z_{{Th}}={tp(Zth)}\\ \\Omega$, $E_{{Th}}={tp(Eth)}$ V')))

# ================================================================ 4.3 Norton
# 4.3.1
Y = lambda *zs: par(*zs)
Zleft = par(3, 8 - 8j) + 4j
ZN = par(Zleft, 40)
# the 8-j8 branch must go to ground (not through a tiny R): rebuild cleanly
V, cu = nodal([('V', 'e1', '0', P(120, 30)), ('Z', 'e1', 'Y', 3), ('Z', 'Y', '0', 8 - 8j),
               ('Z', 'Y', 'X', 4j), ('V', 'e2', '0', 108), ('Z', 'e2', 'X', 40), ('V', 'X', '0', 0)], '0')
# current flowing from X to ground through the short (MNA: a->b inside the source)
IshortXG = cu[6]
# verify using superposition
# exact: E1 alone: X grounded, so XL goes to ground; node Y sees R1(E1), (8-j8) to gnd, j4 to gnd
VY1 = P(120, 30) / 3 / (1 / 3 + 1 / (8 - 8j) + 1 / 4j); Ia1 = VY1 / 4j
Ia2 = 108 / 40                                                     # E2 alone: R3 to the short directly (XL branch has no source)
# E2 alone: current into the short from e2 via R3 = 108/40 (X is held at 0); left side has no source
IN_sup = Ia1 + Ia2
close(IN_sup, IshortXG)
Q('4.3.1', sol(
    note('The scan shows no "a" and "b" labels; the 68 Ω resistor $R_4$ is the element removed, so $a$–$b$ are the terminals across $R_4$ (this is the usual textbook arrangement of this circuit). The long vertical pencil line next to $R_4$ is a student\'s mark and is ignored.', 'book', 'Reading the figure'),
    steps(f'<b>$Z_N$:</b> short both sources and remove $R_4$. Looking in from the terminals: the left part is $R_1=3$ in parallel with ($X_C$ branch $8-j8$), in series with $X_L=j4$: $3\\parallel(8-j8)={tr(par(3,8-8j))}$, then $+j4$ gives ${tr(Zleft)}\\ \\Omega$. That is in parallel with $R_3=40\\ \\Omega$:',
          f'$Z_N=({tr(Zleft)})\\parallel40={tr(ZN)}={tp(ZN)}\\ \\Omega$.',
          f'<b>$I_N$ = the short-circuit current</b> through $a$–$b$ (found by superposition):',
          f'$E_1$ alone ($E_2$ shorted, terminals shorted): the node after $R_1$ is $V_Y=\\dfrac{{E_1/3}}{{1/3+1/(8-j8)+1/(j4)}}={tp(VY1)}$ V, and the current through $X_L$ into the short is $V_Y/(j4)={tp(Ia1)}$ A.',
          f'$E_2$ alone: $E_2$ drives current directly through $R_3$ into the short: $108/40={g(Ia2)}$ A.',
          f'Sum: $I_N={tp(Ia1)}+{g(Ia2)}={tp(IN_sup)}$ A (from $a$ down to $b$ through the short; a direct nodal solution with the terminals shorted gives the same).'),
    ans(f'$Z_N={tp(ZN)}\\ \\Omega$, $I_N={tp(IN_sup)}$ A')),
    flag='4.3.1: no a/b labels are visible; terminals taken across the 68 Ω resistor R4.')

# 4.3.2
IN = 18 / 3 + (-12) / 8; ZN = par(3, 8)
Q('4.3.2', sol(
    p('The terminals are the two points where $R$ is connected (the middle vertical branch). $E_1=18$ V has its + terminal at the top (next to $R_1$); $E_2=12$ V has its − terminal at the top (next to $R_2$), so the node above $E_2$ is at $-12$ V relative to the bottom rail.'),
    steps(f'<b>$R_N$:</b> short both batteries and remove $R$: $R_N=R_1\\parallel R_2=3\\parallel8={g(ZN)}\\ \\Omega$.',
          '<b>$I_N$ (short-circuit current):</b> with the terminals shorted, each branch simply sends its own current into the short: $I_{R_1}=18/3=6$ A (downward into the short) and $I_{R_2}=-12/8=-1.5$ A (because the polarity of $E_2$ pushes current the other way).',
          f'$I_N=6-1.5={g(IN)}$ A (pointing from the top terminal down through the short).'),
    ans(f'$I_N={g(IN)}$ A in parallel with $R_N={g(ZN)}\\ \\Omega$')))

# ================================================================ 4.4
Q('4.4.1', sol(
    p('<b>Millman\'s theorem.</b> Any number of parallel voltage sources, each with its own series impedance, can be replaced by a single voltage source $E_{eq}$ in series with a single impedance $Z_{eq}$:'),
    p('$$E_{eq}=\\frac{E_1/Z_1+E_2/Z_2+\\dots+E_N/Z_N}{1/Z_1+1/Z_2+\\dots+1/Z_N},\\qquad Z_{eq}=\\frac{1}{1/Z_1+1/Z_2+\\dots+1/Z_N}$$'),
    steps('Convert each branch $E_k$ in series with $Z_k$ to a current source $I_k=E_k/Z_k$ in parallel with $Z_k$ (source transformation).',
          'The current sources add: $I_T=\\sum E_k/Z_k$. The impedances are in parallel: $Y_T=\\sum 1/Z_k$, $Z_{eq}=1/Y_T$.',
          'Convert back: $E_{eq}=I_TZ_{eq}$. A source drawn opposite to the assumed polarity enters with a negative sign. A branch with no source simply contributes to $Z_{eq}$ only.'),
    fig('l4_millman', 'Parallel source branches reduced to one equivalent branch.')))

# substitution example
Rs_par = par(4, 12); Vp = 12 * Rs_par / (2 + Rs_par); I2 = Vp / 4; I3 = Vp / 12; It = 12 / (2 + Rs_par)
Q('4.4.2', sol(
    p('<b>Substitution theorem.</b> If the voltage across and the current through any branch of a linear bilateral network are known, that branch can be replaced by an ideal voltage source with the same voltage (and same polarity), or by an ideal current source with the same current (and same direction), and all other currents and voltages in the network remain unchanged.'),
    steps('Why it works: the rest of the network only "sees" the voltage and current at the branch terminals; any element that produces the same $v$–$i$ pair there is indistinguishable to the rest of the network.',
          f'<b>Worked example.</b> A 12 V source with 2 Ω in series feeds 4 Ω in parallel with 12 Ω. $4\\parallel12={g(Rs_par)}\\ \\Omega$, so the parallel pair carries $V={g(Vp)}$ V, and the 4 Ω branch carries $I_2={g(I2)}$ A, the 12 Ω branch $I_3={g(I3)}$ A, and the source supplies ${g(It)}$ A.',
          f'Replace the 4 Ω branch by a {g(Vp)} V source (same polarity). The 12 Ω resistor still sees {g(Vp)} V, so it still carries ${g(I3)}$ A; the 2 Ω still carries $(12-{g(Vp)})/2={g((12-Vp)/2)}$ A, and the new source carries ${g(I2)}$ A: everything is unchanged ✓.',
          'Uses: it justifies replacing a load by an equivalent source when analysing the rest of a circuit, and it underlies the proof of other theorems (for example Thévenin\'s and Millman\'s).'),
    note('The theorem needs a unique solution of the network, and works for a branch containing any element (including a coupled element), as long as the branch voltage and current are known.', 'key', 'Remember')))

Q('4.4.3', sol(
    p('<b>Reciprocity theorem (AC).</b> In a linear bilateral network containing a single sinusoidal voltage source, the phasor current $I$ produced in one branch by a source $E$ placed in another branch is the same as the current produced in the <i>first</i> branch ... more precisely: if $E$ in branch 1 produces $I$ in branch 2, then moving the same source $E$ (with its internal impedance, or a short if ideal) into branch 2 produces the same $I$ in branch 1. Equivalently $E_1/I_2=E_2/I_1$, the <i>transfer impedance</i> is the same both ways.'),
    p('<b>Limitations.</b>'),
    steps('Only <b>one</b> independent source can be present at a time (with several sources, use superposition first and apply reciprocity to each).',
          'The network must be <b>linear and bilateral</b>: resistors, inductors, capacitors, ideal transformers. It fails for networks with diodes, transistors or other nonlinear devices, with dependent (controlled) sources, and with non-reciprocal elements such as gyrators and ferrite isolators.',
          'The source and the response meter must be interchanged keeping the same polarity (so the current keeps the same direction); the source position changes, its impedance does not.',
          'It applies at one frequency (phasor analysis); it does not apply to a network whose elements change with time.')))

# 4.4.4 max power
Zl = 3 + 4j; Zr = 12 + 9j
E1, E2 = 100, 200j
Zp = par(Zl, Zr)
Eoc = (E1 / Zl + E2 / Zr) / (1 / Zl + 1 / Zr)
Zth = Zp - 8j
ZL = Zth.conjugate()
Pmax = abs(Eoc) ** 2 / (4 * Zth.real)
# verify by sweep
V, cu = nodal([('V', 'e1', '0', E1), ('Z', 'e1', 'N', Zl), ('V', 'e2', '0', E2), ('Z', 'e2', 'N', Zr), ('Z', 'N', 'x', ZL), ('Z', 'x', '0', -8j)], '0')
IL = (V['N'] - V['x']) / ZL
close(abs(IL) ** 2 * ZL.real, Pmax)
Q('4.4.4', sol(
    note('The sources are treated as rms phasors. $X_C=8\\ \\Omega$ is in series with $Z_L$ in the figure, so it belongs to the network seen by $Z_L$.', 'book', 'Reading the figure'),
    steps(f'<b>Branch impedances.</b> Left: $R_1+jX_{{L1}}=3+j4$; right: $R_2+jX_{{L2}}=12+j9$.',
          f'<b>$Z_{{Th}}$</b> (sources shorted, looking in at the terminals of $Z_L$): the two branches are in parallel, $(3+j4)\\parallel(12+j9)={tr(Zp)}\\ \\Omega$, and $X_C=-j8$ is in series: $Z_{{Th}}={tr(Zp)}-j8={tr(Zth)}={tp(Zth)}\\ \\Omega$.',
          f'<b>$E_{{Th}}$</b> (load branch open, so $X_C$ carries no current): Millman\'s formula gives $E_{{Th}}=\\dfrac{{E_1/(3+j4)+E_2/(12+j9)}}{{1/(3+j4)+1/(12+j9)}}={tp(Eoc)}$ V.',
          f'<b>Maximum power transfer:</b> $Z_L=Z_{{Th}}^*={tr(ZL)}={tp(ZL)}\\ \\Omega$ (a resistance of ${g(ZL.real)}\\ \\Omega$ and an inductive reactance of ${g(ZL.imag)}\\ \\Omega$).',
          f'$P_{{max}}=\\dfrac{{|E_{{Th}}|^2}}{{4R_{{Th}}}}=\\dfrac{{({g(abs(Eoc))})^2}}{{4({g(Zth.real)})}}={g(Pmax)}$ W. Check: with this $Z_L$ the load current is ${g(abs(IL))}$ A and $I^2R_L={g(abs(IL)**2*ZL.real)}$ W ✓.'),
    ans(f'$Z_L={tr(ZL)}\\ \\Omega$; $P_{{max}}={g(Pmax)}$ W'),
    fig('l4_mpt_curve', 'Power in the load peaks when $R_L=R_{Th}$ (with the reactances cancelled).')))
