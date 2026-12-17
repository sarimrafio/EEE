import math
from common import *

# ---------------------------------------------------------------- 1.1 theory
Q('1.1.1', sol(
    p('<b>Idea.</b> A voltage is induced in a conductor whenever the magnetic flux linking it changes (Faraday: $e=-N\\,d\\Phi/dt$). An AC generator makes the flux change continuously by <i>rotating a coil in a magnetic field</i>.'),
    fig('l1_gen_end', 'End view of a loop turning in a uniform field: the voltage depends on the angle between the loop and the field.'),
    steps('A rectangular coil of $N$ turns, area $A$, turns at angular speed $\\omega$ in a uniform field $B$ between the N and S poles.',
          'At time $t$ the coil normal makes angle $\\theta=\\omega t$ with the field, so the flux linkage is $\\lambda=NBA\\cos\\omega t$.',
          'Faraday\'s law gives $e=-d\\lambda/dt=NBA\\omega\\,\\sin\\omega t=E_m\\sin\\omega t$, a sine wave whose peak is $E_m=NBA\\omega$.',
          'The two coil ends go to <b>slip rings</b> (not a split commutator), so the external load sees the alternating voltage as it is. One revolution gives one cycle, so $f=\\text{rpm}\\times\\text{pole pairs}/60$.'),
    ans('Output $e=E_m\\sin\\omega t$ with $E_m=NBA\\omega$: it grows with turns, field strength, coil area and speed.')))

Q('1.1.2', sol(
    p('<b>Definition.</b> Two sinusoids of the <i>same frequency</i> are compared through their phase angles. Write $v=V_m\\sin(\\omega t+\\theta_v)$ and $i=I_m\\sin(\\omega t+\\theta_i)$.'),
    fig('l1_leadlag', 'The wave that reaches its peak first (further left on the time axis) is the one that leads.'),
    steps('The phase difference is $\\phi=\\theta_v-\\theta_i$.',
          'If $\\phi\\gt 0$ then $v$ <b>leads</b> $i$ by $\\phi$: $v$ reaches each zero-crossing and each peak earlier, by a time $\\phi/\\omega$.',
          'If $\\phi\\lt 0$ then $v$ <b>lags</b> $i$ by $|\\phi|$. If $\\phi=0$ they are <b>in phase</b>. If $|\\phi|=90^\\circ$ they are in <b>quadrature</b>, and if $180^\\circ$ in <b>antiphase</b>.',
          'To compare, first put both into the same form (both sine or both cosine, positive amplitudes), using $\\cos x=\\sin(x+90^\\circ)$ and $-\\sin x=\\sin(x\\pm180^\\circ)$.'),
    ans('Leading and lagging only make sense for waves of equal frequency. In an inductor the current lags the voltage by $90^\\circ$; in a capacitor it leads by $90^\\circ$.')))

# ---------------------------------------------------------------- 1.2 waveform expressions
Q('1.2.1', sol(
    steps('Read the amplitude from the peak, the frequency from the period ($f=1/T$) and the phase from where the first positive lobe starts relative to the origin.',
          '<b>(a)</b> $V_m=0.01$ V, $f=40$ Hz. The positive lobe starts $100^\\circ$ to the <i>right</i> of the origin, so the wave is delayed by $100^\\circ$.',
          '<b>(b)</b> $I_m=2$ mA, $f=10$ kHz. The positive lobe starts $3\\pi/4=135^\\circ$ to the <i>left</i> of the origin, so the wave is advanced by $135^\\circ$.'),
    ans('(a) $v=0.01\\sin(\\omega t-100^\\circ)$ V, with $\\omega=2\\pi(40)=251.3$ rad/s.<br>(b) $i=2\\sin(\\omega t+135^\\circ)$ mA, with $\\omega=2\\pi(10^4)=62.83\\times10^3$ rad/s.')))

Q('1.2.2', sol(
    steps('<b>(a)</b> $V_m=25$ V, $f=60$ Hz. The rising zero-crossing is $30^\\circ$ left of the origin, so the phase is $+30^\\circ$.',
          '<b>(b)</b> $f=1000$ Hz. At $\\omega t=0$ the wave is already negative ($-3$ mA) and its negative lobe began $2\\pi/3=120^\\circ$ earlier: $i=-3\\sin(\\omega t+120^\\circ)$.',
          'Remove the minus sign by adding $180^\\circ$ (or subtracting): $-\\sin x=\\sin(x-180^\\circ)$, so $i=3\\sin(\\omega t+120^\\circ-180^\\circ)=3\\sin(\\omega t-60^\\circ)$.'),
    ans('(a) $v=25\\sin(\\omega t+30^\\circ)$ V, $\\omega=377$ rad/s.<br>(b) $i=3\\sin(\\omega t-60^\\circ)$ mA, $\\omega=2\\pi(1000)=6283$ rad/s. (Equivalent form: $-3\\sin(\\omega t+120^\\circ)$ mA.)')))

# ---------------------------------------------------------------- 1.3 phase relationship
Q('1.3.1', sol(
    p('Convert both waves to the same form (sine, positive amplitude), then subtract phase angles.'),
    steps('<b>(i)</b> $v=2\\cos(\\omega t-30^\\circ)=2\\sin(\\omega t-30^\\circ+90^\\circ)=2\\sin(\\omega t+60^\\circ)$, and $i=5\\sin(\\omega t+60^\\circ)$. The phase angles are both $60^\\circ$.',
          'So $\\phi=60^\\circ-60^\\circ=0^\\circ$: <b>$v$ and $i$ are in phase</b>.',
          '<b>(ii)</b> $v=-4\\cos(\\omega t+90^\\circ)=4\\cos(\\omega t+90^\\circ-180^\\circ)=4\\cos(\\omega t-90^\\circ)=4\\sin\\omega t$. And $i=-2\\sin(\\omega t+10^\\circ)=2\\sin(\\omega t+190^\\circ)=2\\sin(\\omega t-170^\\circ)$.',
          '$\\theta_v-\\theta_i=0^\\circ-(-170^\\circ)=+170^\\circ$: <b>$v$ leads $i$ by $170^\\circ$</b> (equivalently $i$ lags $v$ by $170^\\circ$; they are nearly in antiphase).'),
    ans('(i) in phase. (ii) $v$ leads $i$ by $170^\\circ$ ($i$ lags $v$ by $170^\\circ$).'),
    p('<i>Sketch.</i> (i) two sines of heights 2 and 5 that cross zero together. (ii) a sine of height 4 and a sine of height 2 that is almost its mirror image, shifted $10^\\circ$ from perfect inversion.')))

A = math.hypot(13, 5); ph = math.degrees(math.atan2(5, 13))
Q('1.3.2', sol(
    steps('Write $i=A\\cos(2t-\\varphi)=A\\cos\\varphi\\cos2t+A\\sin\\varphi\\sin2t$. Matching with $13\\cos2t+5\\sin2t$: $A\\cos\\varphi=13$, $A\\sin\\varphi=5$.',
          f'$A=\\sqrt{{13^2+5^2}}={g(A)}$ and $\\varphi=\\tan^{{-1}}(5/13)={g(ph)}^\\circ$, so $i(t)={g(A)}\\cos(2t-{g(ph)}^\\circ)$.',
          f'The voltage is $v(t)=15\\cos(2t-11.8^\\circ)$. Phase of $v$ minus phase of $i$ = $-11.8^\\circ-(-{g(ph)}^\\circ)={g(ph-11.8)}^\\circ$.'),
    ans(f'$v$ <b>leads</b> $i$ by ${g(ph-11.8)}^\\circ$ (about $9.2^\\circ$). Amplitudes: $i$ peaks at {g(A)} A, $v$ at 15 V.')))

Q('1.3.3', sol(
    steps('Convert both to cosines with positive amplitude. $\\sin x=\\cos(x-90^\\circ)$ and $-\\cos x=\\cos(x+180^\\circ)$.',
          '$i_1=-4\\sin(377t+55^\\circ)=-4\\cos(377t-35^\\circ)=4\\cos(377t-35^\\circ+180^\\circ)=4\\cos(377t+145^\\circ)$.',
          '$i_2=-5\\cos(377t-65^\\circ)=5\\cos(377t-65^\\circ+180^\\circ)=5\\cos(377t+115^\\circ)$.',
          'Difference of phases: $145^\\circ-115^\\circ=30^\\circ$.'),
    ans('Phase angle $=30^\\circ$; $i_1$ <b>leads</b> $i_2$ by $30^\\circ$.'),
    p('<i>Phasor diagram.</i> Draw $I_1=4\\angle145^\\circ$ and $I_2=5\\angle115^\\circ$ from the origin: $I_1$ is the one $30^\\circ$ counter-clockwise (ahead), and $I_2$ is longer.')))

Q('1.3.4', sol(
    steps('$v_1=-10\\cos(\\omega t+50^\\circ)=10\\cos(\\omega t+50^\\circ+180^\\circ)=10\\cos(\\omega t-130^\\circ)$.',
          '$v_2=12\\sin(\\omega t-10^\\circ)=12\\cos(\\omega t-10^\\circ-90^\\circ)=12\\cos(\\omega t-100^\\circ)$.',
          'Difference: $-100^\\circ-(-130^\\circ)=30^\\circ$.'),
    ans('Phase angle $30^\\circ$; $v_2$ <b>leads</b> $v_1$ by $30^\\circ$.')))

# ---------------------------------------------------------------- 1.4 phasors
z1 = -3 + 4j; z2 = 8j * P(1, -60)
m1, a1 = pol(z1); m2, a2 = pol(z2)
Q('1.4.1', sol(
    p('A phasor $M\\angle\\theta$ stands for $M\\sin(\\omega t+\\theta)$ (peak convention). If your course uses <b>rms</b> phasors, multiply the amplitude by $\\sqrt2$.'),
    steps(f'<b>(i)</b> $I=-3+j4$ is in the second quadrant: $|I|=\\sqrt{{9+16}}=5$, $\\theta=180^\\circ-\\tan^{{-1}}(4/3)={g(a1)}^\\circ$. So $I=5\\angle{g(a1)}^\\circ$.',
          f'<b>(ii)</b> $V=j8\\,e^{{-j60^\\circ}}=8\\angle90^\\circ\\cdot1\\angle-60^\\circ=8\\angle{g(a2)}^\\circ$.'),
    ans(f'(i) $i=5\\sin(\\omega t+{g(a1)}^\\circ)$ A &nbsp;(rms convention: $7.07\\sin(\\omega t+{g(a1)}^\\circ)$).<br>(ii) $v=8\\sin(\\omega t+{g(a2)}^\\circ)$ V &nbsp;(rms convention: $11.31\\sin(\\omega t+{g(a2)}^\\circ)$).')),
    flag='1.4.1(ii): the exponent is blurred in the scan; $-j60^\\circ$ was assumed.')

Q('1.4.2', sol(
    steps('Convert every sinusoid to a <b>cosine</b>, then drop $\\cos\\omega t$ and keep amplitude and phase.',
          '<b>(i)</b> $i=6\\cos(50t-40^\\circ)$ A is already a cosine: $I=6\\angle-40^\\circ$ A.',
          '<b>(ii)</b> $v=-4\\sin(30t-50^\\circ)$. Use $-\\sin x=\\cos(x+90^\\circ)$: $v=4\\cos(30t-50^\\circ+90^\\circ)=4\\cos(30t+40^\\circ)$.'),
    ans('(i) $I=6\\angle-40^\\circ$ A &nbsp; (ii) $V=4\\angle40^\\circ$ V.')))

c = 1 / (0.02 * P(1, 10)) ** 2 * (2 / 1j) ** 3 * 1 / (36 - 1j * math.sqrt(900))
a_ = 1 / (0.02 * P(1, 10)) ** 2
b_ = (2 / 1j) ** 3
d_ = 1 / (36 - 30j)
Q('1.4.3', sol(
    steps(f'$\\dfrac{{1}}{{(0.02\\angle10^\\circ)^2}}=\\dfrac{{1}}{{0.0004\\angle20^\\circ}}={tp(a_)}$.',
          f'$\\dfrac2j=-j2=2\\angle-90^\\circ$, so $\\left(\\dfrac2j\\right)^3=8\\angle-270^\\circ=8\\angle90^\\circ=j8$.',
          f'$6^2-j\\sqrt{{900}}=36-j30=46.86\\angle-39.81^\\circ$, so its reciprocal is ${tp(d_)}$.',
          f'Multiply magnitudes and add angles: ${tp(c)}$. In rectangular form this is ${tr(c)}$.'),
    ans(f'$z={tr(c)}$')))

# 1.4.4
E1 = P(50, 30) + P(50, 60)
Q('1.4.4', sol(
    steps('The two voltage boxes are in series, so by KVL $e_{in}=v_a+v_b$. Add them as phasors, never as raw amplitudes.',
          f'Peak phasors: $V_a=50\\angle30^\\circ$ and $V_b=50\\angle60^\\circ$. In rectangular form $V_a=43.30+j25$ and $V_b=25+j43.30$.',
          f'Sum: $E_{{in}}={tr(E1)}={tp(E1)}$ (peak).',
          f'With rms phasors (as the question\'s note suggests): $V_a=35.36\\angle30^\\circ$, $V_b=35.36\\angle60^\\circ$, $E_{{in}}={tp(E1/math.sqrt(2))}$ V rms. The time function is the same either way.'),
    ans(f'$e_{{in}}={g(abs(E1))}\\sin(377t+45^\\circ)$ V.'),
    p('<i>(ii) Sketch.</i> $v_a$ and $v_b$ have equal peaks 50 V, $v_b$ ahead of $v_a$ by $30^\\circ$. $e_{in}$ is the tallest curve (96.6 V), lying exactly between them, at $45^\\circ$. Period $T=1/60=16.67$ ms.'),
    note('The circuit is read as the two sources in series. If your paper shows them differently, the same phasor method applies with the proper sign.', 'book', 'Reading the figure')))

iS = P(20, 60); i2 = P(6, -30); i1 = iS - i2
Q('1.4.5', sol(
    steps('KCL at the top node: $i_s=i_1+i_2$, so $i_1=i_s-i_2$.',
          f'Peak phasors in µA: $I_s=20\\angle60^\\circ={tr(iS)}$ and $I_2=6\\angle-30^\\circ={tr(i2)}$.',
          f'$I_1=I_s-I_2={tr(i1)}={tp(i1)}$ µA.'),
    ans(f'$i_1={g(abs(i1))}\\times10^{{-6}}\\sin(\\omega t+{g(pol(i1)[1])}^\\circ)$ A.')))

# ---------------------------------------------------------------- 1.5 average / rms / form factor
Q('1.5.1', sol(
    steps('The average over a period is (area under the curve)/(period). Count the area segment by segment.',
          'Ramp 0 → 20 mA over 4 ms (a triangle): area $=\\tfrac12(4\\text{ ms})(20\\text{ mA})=40$ mA·ms.',
          'Negative step $-5$ mA for 2 ms: area $=-10$ mA·ms. Zero level for the last 2 ms: area 0.',
          'Period $T=8$ ms, so $I_{av}=\\dfrac{40-10}{8}=3.75$ mA.'),
    ans('$I_{av}=3.75$ mA')))

lv = [(3, 2), (2, 2), (1, 2), (-1, 2), (-2, 4)]
msq = sum(v * v * t for v, t in lv) / 12
Q('1.5.2', sol(
    steps('rms $=\\sqrt{\\text{mean of the square}}$. Square the level, multiply by its duration, add, divide by the period ($T=12$ s).',
          '$3^2(2)+2^2(2)+1^2(2)+(-1)^2(2)+(-2)^2(4)=18+8+2+2+16=46$ V²·s.',
          f'$V_{{rms}}=\\sqrt{{46/12}}=\\sqrt{{{g(msq)}}}$.'),
    ans(f'$V_{{rms}}={g(math.sqrt(msq))}$ V'),
    note('The scan cuts off the lowest level (8 s to 12 s). It was read as $-2$ V. If your paper shows another level $L$, use $V_{rms}=\\sqrt{(30+4L^2)/12}$.')),
    flag='1.5.2: the lowest level (8 to 12 s) is cut off in the scan; assumed −2 V. General formula given on the page.')

# 1.5.3 trapezoid, unit peak
import numpy as np
t = np.linspace(0, 8, 800001)
v = np.interp(t, [0, 1, 3, 5, 7, 8], [0, 1, 1, -1, -1, 0])
rms = math.sqrt(np.trapezoid(v ** 2, t) / 8); av = np.trapezoid(abs(v), t) / 8
Q('1.5.3', sol(
    p('The peak value is not legible, so call it $V_m$; the two factors are pure ratios and do not depend on it.'),
    steps('One period is 8 units: rise $0\\to V_m$ (0–1), flat $V_m$ (1–3), straight fall $V_m\\to-V_m$ (3–5), flat $-V_m$ (5–7), rise $-V_m\\to0$ (7–8).',
          'Area of $v^2$ in each piece (in units of $V_m^2$): first ramp $\\tfrac13$; flat top $2$; the long fall $\\tfrac23$; flat bottom $2$; last ramp $\\tfrac13$. Total $=\\tfrac{16}{3}$, so the mean square is $\\tfrac{16}{3}/8=\\tfrac23V_m^2$ and $V_{rms}=0.8165\\,V_m$.',
          'Area of $|v|$ (units of $V_m$): first ramp $0.5$; flat top $2$; the long fall gives two triangles, $1$; flat bottom $2$; last ramp $0.5$. Total $6$, so the rectified average is $6/8=0.75\\,V_m$.',
          f'Peak factor $=V_m/V_{{rms}}=1/0.8165=1.2247$. Form factor $=V_{{rms}}/V_{{av}}=0.8165/0.75=1.0887$.'),
    ans('Peak factor $=1.225$, form factor $=1.089$ (compare: a sine wave has 1.414 and 1.111).'),
    note('Checked numerically: rms = ' + f'{rms:.4f}' + ' V<sub>m</sub>, mean|v| = ' + f'{av:.4f}' + ' V<sub>m</sub>. The hand-drawn wave was read as above; the peak value is symbolic.', 'book', 'Check')),
    flag='1.5.3: the peak value is not legible, so the answer is given as ratios (they do not depend on it).')

# ---------------------------------------------------------------- 1.6
Q('1.6.1', sol(
    fig('l2_pure_rlc', 'Voltage, current and phasors for R, L and C.'),
    p('Put $v=V_m\\sin\\omega t$ across each element. In the frequency domain every element becomes an <b>impedance</b>: $V=Z\\,I$.'),
    table(['Element', 'Time domain', 'Phasor relation', 'Impedance', 'Phase'], [
          ['Resistor', '$v=Ri$', '$V=RI$', '$Z_R=R$', '$i$ in phase with $v$'],
          ['Inductor', '$v=L\\,di/dt$', '$V=j\\omega L\\,I$', '$Z_L=j\\omega L=jX_L$', '$i$ lags $v$ by $90^\\circ$'],
          ['Capacitor', '$i=C\\,dv/dt$', '$V=\\dfrac{1}{j\\omega C}I$', '$Z_C=\\dfrac1{j\\omega C}=-jX_C$', '$i$ leads $v$ by $90^\\circ$']]),
    p('Differentiation becomes multiplication by $j\\omega$, which is why $j$ (a $90^\\circ$ turn) appears in $L$ and $C$.')))

Q('1.6.2', sol(
    table(['Element', 'Impedance $Z$', 'Admittance $Y=1/Z$', 'At dc ($\\omega\\to0$)', 'At very high $f$ ($\\omega\\to\\infty$)'], [
          ['R', '$R$', '$G=1/R$', '$R$', '$R$'],
          ['L', '$j\\omega L$', '$\\dfrac1{j\\omega L}=-j\\dfrac1{\\omega L}$', '$0$: a <b>short circuit</b>', '$\\infty$: an <b>open circuit</b>'],
          ['C', '$\\dfrac1{j\\omega C}=-j\\dfrac1{\\omega C}$', '$j\\omega C$', '$\\infty$: an <b>open circuit</b>', '$0$: a <b>short circuit</b>']]),
    p('Admittance is $Y=G+jB$ (conductance + susceptance). Inductive susceptance is negative, capacitive positive. At dc an inductor is just a piece of wire and a capacitor blocks current; at high frequency the roles swap, which is the basis of filters.')))

Xc = 1 / (400 * 1e-6)
Q('1.6.3', sol(
    steps(f'$X_C=\\dfrac1{{\\omega C}}=\\dfrac1{{400(10^{{-6}})}}={g(Xc)}\\ \\Omega$.',
          f'$I_m=V_m/X_C=30/{g(Xc)}=12$ mA.',
          'In a capacitor the current <b>leads</b> the voltage by $90^\\circ$. Check with $i=C\\,dv/dt=10^{-6}(400)(30)\\cos400t=12\\cos400t$ mA.'),
    ans('$i=12\\sin(400t+90^\\circ)$ mA $=12\\cos400t$ mA'),
    p('<i>Sketch.</i> $v$ peaks at 30 V; $i$ peaks at 12 mA and reaches its peak a quarter-cycle ($90^\\circ$) <i>before</i> $v$, i.e. $i$ is at its maximum when $v$ crosses zero going up.')))

Im = 100 / 25; L = 25 / 314
Q('1.6.4', sol(
    steps('The loop is the source $e$ across one inductor with $X_L=25\\ \\Omega$.',
          f'$I_m=E_m/X_L=100/25={g(Im)}$ A. In an inductor the current lags the voltage by $90^\\circ$, so $i=4\\sin(314t+60^\\circ-90^\\circ)$.',
          f'$X_L=\\omega L\\Rightarrow L=\\dfrac{{25}}{{314}}={g(L*1000)}$ mH.',
          'Power: $P=VI\\cos\\theta$ with $\\theta=90^\\circ$ and $\\cos90^\\circ=0$.'),
    ans(f'(a) $i=4\\sin(314t-30^\\circ)$ A. (b) $L={g(L*1000)}$ mH. (c) $P=0$ W: an ideal inductor stores energy and returns it, it dissipates none.')))

Q('1.6.5', sol(
    steps('Phasors (peak): $I=6\\angle-60^\\circ$ A, $Z_C=-jX_C=0.5\\angle-90^\\circ\\ \\Omega$.',
          '$V=I\\,Z_C=(6\\angle-60^\\circ)(0.5\\angle-90^\\circ)=3\\angle-150^\\circ$ V.'),
    ans('$v=3\\sin(\\omega t-150^\\circ)$ V'),
    p('<i>Curves and phasors.</i> $i$ has peak 6 A and phase $-60^\\circ$; $v$ has peak 3 V and phase $-150^\\circ$. So $v$ <b>lags</b> $i$ by $90^\\circ$ (current leads, as it must in a capacitor). On the phasor diagram draw $I$ at $-60^\\circ$ (length 6) and $V$ at $-150^\\circ$ (length 3, different scale), a right angle apart.'),
    note('The source current direction in the figure is taken as flowing into the capacitor.', 'book', 'Reading the figure')))

# ---------------------------------------------------------------- 1.7
tt = 3e-3; w = 60 * math.pi
iv = 5 * math.sin(w * tt); di = 5 * w * math.cos(w * tt)
p1 = 4 * iv * iv; v2 = 2 * di; p2 = v2 * iv
Q('1.7.1', sol(
    steps(f'At $t=3$ ms the angle is $60\\pi(0.003)=0.18\\pi=32.4^\\circ$. So $i=5\\sin32.4^\\circ={g(iv)}$ A.',
          f'<b>(i)</b> $v=4i$: $p=vi=4i^2=4({g(iv)})^2={g(p1)}$ W.',
          f'<b>(ii)</b> $v=2\\,di/dt=2(5)(60\\pi)\\cos(60\\pi t)={g(10*w)}\\cos(60\\pi t)$. At 3 ms: $v={g(v2)}$ V.',
          f'$p=vi=({g(v2)})({g(iv)})={g(p2)}$ W.'),
    ans(f'(i) $p={g(p1)}$ W &nbsp; (ii) $p={g(p2)}$ W (positive: the element is absorbing power at that instant).')))

# ---------------------------------------------------------------- 1.8
Q('1.8.1', sol(
    fig('l3_mesh_circuit', 'Lecture example with different values: a circuit with two meshes: KVL around each loop, KCL at each node.'),
    steps('<b>KCL (Kirchhoff\'s current law).</b> The algebraic sum of the currents at any node is zero: $\\sum I_{in}=\\sum I_{out}$. Charge cannot pile up at a junction. Example: at a node with $I_1$ in and $I_2$, $I_3$ out, $I_1=I_2+I_3$.',
          '<b>KVL (Kirchhoff\'s voltage law).</b> The algebraic sum of the voltages around any closed loop is zero: $\\sum V_{rise}=\\sum V_{drop}$. Energy is conserved. Example: $E-IR_1-IR_2=0$ in a series loop.',
          'Rules of use: pick a loop direction, treat a rise as $+$ and a drop as $-$; in AC, apply both laws to <b>phasors</b>, not to rms magnitudes.')))

Q('1.8.2', sol(
    steps('<b>(i)</b> $R_3$ (3.3 Ω) is connected at one end only; its other end is a free terminal. No current can flow in it, so it contributes nothing.',
          '$R_1$, $R_2$ and $R_4$ are in series between the two terminals: $R_T=1.2+2.7+8.2=12.1\\ \\Omega$.',
          '<b>(ii)</b> All five resistors are in one series path: $R_T=8.2+10+9.1+1.8+2.7=31.8$ kΩ.'),
    ans('(i) $R_T=12.1\\ \\Omega$ &nbsp; (ii) $R_T=31.8\\ \\mathrm{k\\Omega}$')))

Q('1.8.3', sol(
    steps('A <b>node</b> is a point where three or more elements join; a <b>branch</b> is a path with one element (or elements in series) between nodes.',
          'Nodes: (a) the junction of 1 Ω, 8 Ω and 4 Ω; (b) the junction of 4 Ω, 5 Ω and the 2 A source (they share the top wire); (c) the bottom wire joining the 12 V source, 8 Ω, 5 Ω and the 2 A source.',
          'Branches: (12 V + 1 Ω in series), 4 Ω, 8 Ω, 5 Ω, 2 A source.'),
    ans('<b>5 branches and 3 nodes</b>. Check: $b=n+l-1\\Rightarrow5=3+l-1$, so there are $l=3$ independent loops.'),
    p('If you count the 12 V source and the 1 Ω resistor as separate branches (adding a node between them) you get 6 branches and 4 nodes. Both counts satisfy $b=n+l-1$ with $l=3$.')))

# 1.8.4  nodes: T (top, tied to source +), G, M1, M2, X (bottom-right)
V, cur = nodal([('V', 'T', 'G', 24), ('Z', 'T', 'M1', 20), ('Z', 'M1', 'G', 10), ('Z', 'M1', 'M2', 40),
                ('Z', 'T', 'M2', 60), ('Z', 'M2', 'X', 50), ('Z', 'X', 'G', 20)], ref='G')
Io = -cur[0].real  # source current leaving + terminal
V1 = V['M1'].real; V2 = V['M2'].real
Q('1.8.4', sol(
    steps('The 24 V source sits directly across the top wire and the bottom wire, so every network branch has 24 V across it. $I_o$ is the total current the source delivers.',
          'The right-hand column is $50+20=70\\ \\Omega$ from node $M_2$ to the bottom wire; the left column has the 10 Ω from node $M_1$ to the bottom.',
          f'Write KCL at the two middle nodes, with $T=24$ V and ground at the bottom: <br>$\\dfrac{{V_1-24}}{{20}}+\\dfrac{{V_1}}{{10}}+\\dfrac{{V_1-V_2}}{{40}}=0$, &nbsp; $\\dfrac{{V_2-24}}{{60}}+\\dfrac{{V_2}}{{70}}+\\dfrac{{V_2-V_1}}{{40}}=0$.',
          f'Solving: $V_1={g(V1)}$ V and $V_2={g(V2)}$ V.',
          f'Current drawn from the source: $I_o=\\dfrac{{24-V_1}}{{20}}+\\dfrac{{24-V_2}}{{60}}={g((24-V1)/20)}+{g((24-V2)/60)}={g(Io)}$ A.'),
    ans(f'$I_o\\approx{g(Io)}$ A'),
    note('$I_o$ is read as the total source current (the arrow sits on the top wire at the source).', 'book', 'Reading the figure')))

# 1.8.5
V, cur = nodal([('I', '0', 'B', 0.03), ('Z', 'A', 'B', 1000), ('Z', 'A', '0', 3000), ('Z', 'B', '0', 5000), ('Z', 'B', '0', 20000)])
v1 = V['A'].real; v2 = V['B'].real
Q('1.8.5', sol(
    steps('The 30 mA source, the 5 kΩ and the 20 kΩ all join the same top wire, so they share one node voltage, $v_2$. The 1 kΩ and 3 kΩ in series form a second path between that wire and the bottom.',
          '$5\\,\\mathrm{k}\\parallel20\\,\\mathrm{k}=\\dfrac{5\\cdot20}{25}=4\\ \\mathrm{k\\Omega}$ and $1+3=4\\ \\mathrm{k\\Omega}$. Two equal 4 kΩ in parallel give $2$ kΩ.',
          f'<b>(i)</b> $v_2=(30\\ \\text{{mA}})(2\\ \\text{{k}}\\Omega)={g(v2)}$ V. The 1 kΩ + 3 kΩ branch is a voltage divider: $v_1=v_2\\dfrac{3}{1+3}={g(v1)}$ V.',
          f'<b>(ii)</b> $P_{{3k}}=v_1^2/3000={g(v1**2/3000)}$ W and $P_{{20k}}=v_2^2/20000={g(v2**2/20000)}$ W.',
          f'<b>(iii)</b> The source supplies $P=v_2I={g(v2*0.03)}$ W.',
          f'Check: $P_{{1k}}={g((v2-v1)**2/1000)}$, $P_{{5k}}={g(v2**2/5000)}$ W; sum of all four resistors $={g(v1**2/3000+v2**2/20000+(v2-v1)**2/1000+v2**2/5000)}$ W, equal to the power supplied.'),
    ans(f'(i) $v_1={g(v1)}$ V, $v_2={g(v2)}$ V &nbsp; (ii) $P_{{3k}}={g(v1**2/3000)}$ W, $P_{{20k}}={g(v2**2/20000)}$ W &nbsp; (iii) $P_s={g(v2*0.03)}$ W')))

# ---------------------------------------------------------------- 1.9
iL = 10 * 6 / (6 + 2); vC = iL * 2
Q('1.9.1', sol(
    steps('At dc the inductor is a <b>short</b> and the capacitor is an <b>open circuit</b>, so the 10 A source feeds the 6 Ω and 2 Ω in parallel (the shorted inductor is in series with the 2 Ω branch).',
          f'Current divider: $i_L=10\\cdot\\dfrac{{6}}{{6+2}}={g(iL)}$ A (through the 2 Ω); the other $2.5$ A goes through the 6 Ω.',
          f'The capacitor is across the 2 Ω: $v_C=i_L\\times2={g(vC)}$ V.',
          f'<b>(ii)</b> $W_C=\\tfrac12Cv_C^2=\\tfrac12(4)({g(vC)})^2={g(0.5*4*vC**2)}$ J and $W_L=\\tfrac12Li_L^2=\\tfrac12(6)({g(iL)})^2={g(0.5*6*iL**2)}$ J.'),
    ans(f'(i) $v_C={g(vC)}$ V, $i_L={g(iL)}$ A &nbsp; (ii) $W_C={g(0.5*4*vC**2)}$ J, $W_L={g(0.5*6*iL**2)}$ J')))

I = 60 / 70
Q('1.9.2', sol(
    steps('Under dc both capacitors are open circuits, so no current flows in the 50 Ω resistor or in either capacitor.',
          'Only one loop carries current: 60 V source, 20 Ω, 10 Ω and the 40 Ω (the 40 Ω is across $C_1$).',
          f'$I=\\dfrac{{60}}{{20+10+40}}=\\dfrac{{60}}{{70}}={g(I)}$ A.',
          f'$v_1$ is across the 40 Ω: $v_1=40I={g(40*I)}$ V.',
          f'$v_2$ is across $C_2$ whose other end hangs from the 50 Ω carrying no current, so $v_2$ equals the voltage at the junction of 10 Ω, 20 Ω and 50 Ω: $v_2=60-20I={g(60-20*I)}$ V.'),
    ans(f'$v_1={g(40*I)}$ V $(=240/7)$, $v_2={g(60-20*I)}$ V $(=300/7)$')))
