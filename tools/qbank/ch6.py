import math
import numpy as np
from common import *
from ch3 import close

E = math.e

# 6.1.1  values of the source and the series resistor are cut off
Q('6.1.1', sol(
    note('The top of the scan is cut off: the source voltage $E$ and the series resistor $R_s$ cannot be read. The method and the time constant are exact; the initial voltage is given as a formula in $E$ and $R_s$.', 'warn', 'Missing data'),
    steps('<b>Before $t=0$</b> the switch has been closed a long time, so the circuit is in dc steady state: the capacitor is an open circuit and the source feeds $R_s$ in series with the 4 kΩ resistor. The output voltage, which is also the capacitor voltage, is the divider value',
          '$v_o(0^-)=V_0=E\\dfrac{4\\ \\text{k}\\Omega}{R_s+4\\ \\text{k}\\Omega}$. A capacitor voltage cannot jump, so $v_o(0^+)=V_0$.',
          '<b>After the switch opens</b> the source and $R_s$ are disconnected. What remains is the 4 kΩ resistor in parallel with the 3 mF capacitor: a source-free RC circuit.',
          f'Time constant $\\tau=RC=(4\\times10^3)(3\\times10^{{-3}})={g(4000*3e-3)}$ s.',
          'Natural response: $v_o(t)=V_0\\,e^{-t/\\tau}$, so',
          '$$v_o(t)=V_0\\,e^{-t/12}\\ \\text{V},\\quad t\\gt0,\\qquad V_0=E\\,\\dfrac{4\\text{ k}\\Omega}{R_s+4\\text{ k}\\Omega}.$$',
          f'The voltage is $36.8\\%$ of $V_0$ after 12 s, $5\\%$ after 36 s and under $1\\%$ after $5\\tau=60$ s.'),
    ans('$v_o(t)=V_0e^{-t/12}$ V for $t\\gt0$, with $\\tau=12$ s and $V_0=E\\cdot4\\text{k}/(R_s+4\\text{k})$'),
    fig('l6_rc_curves', 'A source-free RC discharge: the voltage falls as $e^{-t/\\tau}$.')),
    flag='6.1.1: the source voltage and the series resistor are cut off at the top of the scan; the answer is given in terms of V0 with τ = 12 s.')

# 6.1.2  (switch closes at t=0)  -- cross-check by integrating the ODE
def sim_close(T=2.0, n=200000):
    L, R8 = 4.0, 8.0
    # node N: V = (24/4 + 0 ...)  thevenin 12 V / 2 ohm
    i = 0.0; dt = T / n; out = []
    for k in range(n):
        didt = (12 - (2 + R8) * i) / L
        i += didt * dt
    return i
close(sim_close(), 1.2 * (1 - E ** (-2.5 * 2.0)), tol=1e-3)
Q('6.1.2', sol(
    note('The switch is drawn open with an arrow toward its contact, so it is read as <b>closing at $t=0$</b> (the usual way this symbol is drawn). If it were instead a switch that <i>opens</i> at $t=0$ after being closed for a long time, the answer would be $i_o=1.2e^{-3t}$ A (the coil discharging through $8+4=12\\ \\Omega$, $\\tau=4/12=\\tfrac13$ s).', 'warn', 'Reading the figure'),
    steps('<b>Initial value.</b> Before $t=0$ the switch is open, so there is no source in the circuit and no inductor current: $i_o(0^+)=i_o(0^-)=0$.',
          '<b>After closing</b>, find the Thévenin equivalent of everything to the left of the inductor branch ($4\\text{ H}+8\\ \\Omega$): $V_{Th}=24\\dfrac{4}{4+4}=12$ V and $R_{Th}=4\\parallel4=2\\ \\Omega$.',
          '<b>Final value.</b> In dc steady state the inductor is a short, so $i_o(\\infty)=\\dfrac{V_{Th}}{R_{Th}+8}=\\dfrac{12}{10}=1.2$ A.',
          '<b>Time constant.</b> $\\tau=\\dfrac{L}{R_{Th}+8}=\\dfrac{4}{10}=0.4$ s.',
          'General first-order solution $i=i(\\infty)+[i(0)-i(\\infty)]e^{-t/\\tau}$ gives',
          '$$i_o(t)=1.2\\left(1-e^{-2.5t}\\right)\\ \\text{A},\\quad t\\gt0.$$',
          f'At $t=\\tau=0.4$ s it has reached $1.2(1-e^{{-1}})={g(1.2*(1-1/E))}$ A (63.2 % of the final value). A numerical integration of the circuit equation gives the same curve.'),
    ans('$i_o(t)=1.2\\,(1-e^{-2.5t})$ A for $t\\gt0$'),
    fig('qb_trans_612_613', 'Left: $i_o(t)$ for Q 6.1.2. Right: $v(t)$ for Q 6.1.3.')),
    flag='6.1.2: the switch symbol is read as closing at t = 0; the alternative reading (opening) gives 1.2e^(-3t) A and is noted on the page.')

# 6.1.3 series RLC (overdamped), v(0) assumed 0
R, L, C = 10.0, 4.0, 0.25
a = R / (2 * L); w0 = 1 / math.sqrt(L * C)
s1 = -a + math.sqrt(a * a - w0 * w0); s2 = -a - math.sqrt(a * a - w0 * w0)
i0 = 20 / (30 + 10)
def coef(V0):
    # v(0)=V0, dv/dt(0) = -i0/C
    d = -i0 / C
    A1 = (d - s2 * V0) / (s1 - s2); A2 = V0 - A1
    return A1, A2
A1, A2 = coef(0.0)
v = lambda t: A1 * E ** (s1 * t) + A2 * E ** (s2 * t)
# numerical cross-check of  L di/dt = v - R i ;  C dv/dt = -i
vv, ii, dt = 0.0, i0, 1e-5
for k in range(int(3.0 / dt)):
    di = (vv - R * ii) / L; dv = -ii / C
    ii += di * dt; vv += dv * dt
close(vv, v(3.0), tol=1e-3)
Q('6.1.3', sol(
    note('Before $t=0$ the capacitor is connected to nothing (its top plate is wired only to contact B), so the figure gives no initial charge. It is taken as <b>uncharged, $v(0)=0$</b>. For an initial voltage $V_0$ the constants become $A_1=\\tfrac43(V_0-1)$, $A_2=\\tfrac13(4-V_0)$ (same exponents).', 'warn', 'Assumption'),
    steps(f'<b>Before $t=0$</b> (switch at A, dc steady state): the coil is a short, so the current is $i(0^-)=\\dfrac{{20}}{{30+10}}={g(i0)}$ A through the coil and 10 Ω. The inductor current cannot jump, so $i(0^+)={g(i0)}$ A. ("Make-before-break" makes sure this current always has a path.)',
          '<b>After $t=0$</b> (switch at B) the source and the 30 Ω are disconnected, leaving a source-free series loop: capacitor, 4 H and 10 Ω.',
          f'$\\alpha=\\dfrac{{R}}{{2L}}=\\dfrac{{10}}{{8}}={g(a)}$ s$^{{-1}}$ and $\\omega_0=\\dfrac1{{\\sqrt{{LC}}}}=\\dfrac1{{\\sqrt{{4(0.25)}}}}={g(w0)}$ rad/s. Since $\\alpha\\gt\\omega_0$ the response is <b>overdamped</b>.',
          f'$s_{{1,2}}=-\\alpha\\pm\\sqrt{{\\alpha^2-\\omega_0^2}}=-1.25\\pm0.75=\\ {g(s1)},\\ {g(s2)}$. So $v(t)=A_1e^{{-0.5t}}+A_2e^{{-2t}}$.',
          f'<b>Initial conditions.</b> $v(0)=0\\Rightarrow A_1+A_2=0$. The coil current is supplied by the top plate of the capacitor (the loop current leaves the + plate of $v$), so the capacitor discharges: $C\\dfrac{{dv}}{{dt}}=-i$ and $\\dfrac{{dv}}{{dt}}(0)=-\\dfrac{{{g(i0)}}}{{0.25}}=-2$ V/s: $-0.5A_1-2A_2=-2$.',
          f'Solving: $A_1={g(A1)}$, $A_2={g(A2)}$.',
          f'$$v(t)=\\tfrac43\\left(e^{{-2t}}-e^{{-0.5t}}\\right)={g(A2)}e^{{-2t}}{g(A1)}e^{{-0.5t}}\\ \\text{{V}},\\quad t\\gt0.$$',
          f'The voltage goes slightly negative (the coil current pulls charge off the top plate and the capacitor is charged the other way), reaches a minimum of about ${g(min(v(k/1000) for k in range(1,6000)))}$ V near $t={g(math.log(s2/s1)/(s1-s2))}$ s, and then decays to zero. A step-by-step numerical integration of the loop equations agrees.'),
    ans('$v(t)=\\tfrac43\\left(e^{-2t}-e^{-0.5t}\\right)$ V for $t\\gt0$ (with $v(0)=0$)'),
    fig('l6_damping_curves', 'The overdamped response (blue) compared with critical damping and underdamping.')),
    flag='6.1.3: the capacitor is isolated before t = 0, so its initial voltage is not given; assumed 0 (the general constants are shown on the page).')

# 6.1.4
E0, Rr, Cc, v0 = 40, 200, 1000e-6, 25
tau = Rr * Cc
vC = lambda t: E0 + (v0 - E0) * E ** (-t / tau)
iC = lambda t: (E0 - v0) / Rr * E ** (-t / tau)
Q('6.1.4', sol(
    steps(f'<b>Time constant:</b> $\\tau=RC=200\\times1000\\times10^{{-6}}={g(tau)}$ s. The capacitor starts at 25 V, the source is 40 V, so it charges toward 40 V.',
          f'<b>(i)</b> $v_C(t)=E+(V_0-E)e^{{-t/\\tau}}=40+(25-40)e^{{-t/0.2}}=40-15e^{{-5t}}\\ \\text{{V}}$.',
          f'<b>(ii)</b> $i_C=\\dfrac{{E-v_C}}{{R}}=\\dfrac{{15}}{{200}}e^{{-5t}}=75e^{{-5t}}\\ \\text{{mA}}$ (the current jumps to $75$ mA the instant the switch closes and then decays).',
          f'<b>(iii)</b> At $t=0.1$ s, $e^{{-0.5}}={g(E**-0.5)}$: $v_C=40-15({g(E**-0.5)})={g(vC(0.1))}$ V and $i_C=75({g(E**-0.5)})={g(iC(0.1)*1000)}$ mA.',
          '<b>(iv)</b> Sketch: $v_C$ starts at 25 V and rises exponentially to 40 V (about 63 % of the way in 0.2 s, essentially done after $5\\tau=1$ s). $i_C$ starts at 75 mA and decays to zero. Note that $v_C$ does not jump at $t=0$ but $i_C$ does.'),
    ans(f'$v_C=40-15e^{{-5t}}$ V; $i_C=75e^{{-5t}}$ mA; at 0.1 s: $v_C={g(vC(0.1))}$ V, $i_C={g(iC(0.1)*1000)}$ mA'),
    fig('qb_cap_charge', 'Charging from 25 V toward 40 V with $\\tau=0.2$ s.')))

# 6.1.5
Q('6.1.5', sol(
    note('The upper half of this figure (the resistor network and the contacts $a$ and $b$ of the switch) is cut off in the scan, so the numbers cannot be completed. Only the capacitor ($\\tfrac1{40}$ F), a 2 Ω resistor, the 12 V and 10 V sources and the labels $v$ and $v_R$ are visible. The full method is given; if you send the complete figure the numbers can be filled in.', 'warn', 'Missing data'),
    steps('<b>1. Initial value.</b> With the switch in position $a$ for a long time, the capacitor is an open circuit. Find the dc voltage across it in that circuit; this is $v(0^-)=v(0^+)=V_0$ (capacitor voltage cannot jump).',
          '<b>2. Final value.</b> With the switch in position $b$, find the dc steady-state capacitor voltage ($C$ open again): $v(\\infty)=V_f$.',
          '<b>3. Time constant.</b> After the switch moves, find $R_{Th}$ seen by the capacitor (all independent sources set to zero): $\\tau=R_{Th}C=R_{Th}/40$ seconds.',
          '<b>4. Response.</b> $v(t)=V_f+(V_0-V_f)e^{-t/\\tau}$ for $t\\gt0$.',
          '<b>5. Resistor voltage.</b> Write KVL or KCL around the loop that contains the 10 V source and $R$: $v_R$ follows from $v(t)$ (it is not continuous at $t=0$ in general), or use $v_R=i_R R$ with $i_R=C\\dfrac{dv}{dt}+\\dots$ as the loop dictates.'),
    ans('Method only: $v(t)=V_f+(V_0-V_f)e^{-t/\\tau}$ with $\\tau=R_{Th}/40$ s; $v_R(t)$ from KVL.'),
    fig('l6_rc_curves', 'Same first-order recipe: initial value, final value, time constant.')),
    flag='6.1.5: the top half of the figure is cut off, so only the method can be given.')

# 6.2.1
Q('6.2.1', sol(
    p('Take a series RLC circuit with a constant source and write KVL after the transient: $L\\dfrac{di}{dt}+Ri+\\dfrac1C\\int i\\,dt=V$. Differentiating once (the constant $V$ disappears):'),
    p('$$L\\frac{d^2i}{dt^2}+R\\frac{di}{dt}+\\frac{i}{C}=0\\quad\\Rightarrow\\quad \\frac{d^2i}{dt^2}+2\\alpha\\frac{di}{dt}+\\omega_0^2\\,i=0,\\qquad \\alpha=\\frac R{2L},\\ \\ \\omega_0=\\frac1{\\sqrt{LC}}.$$'),
    p('Trying $i=Ae^{st}$ gives the characteristic equation $s^2+2\\alpha s+\\omega_0^2=0$, so $s_{1,2}=-\\alpha\\pm\\sqrt{\\alpha^2-\\omega_0^2}$.'),
    table(['Case', 'Criterion', 'Roots', 'Transient current'],
          [['(i) Overdamped', '$\\alpha\\gt\\omega_0$, i.e. $R\\gt2\\sqrt{L/C}$', 'two distinct real negative roots', '$i=A_1e^{s_1t}+A_2e^{s_2t}$'],
           ['(ii) Critically damped', '$\\alpha=\\omega_0$, i.e. $R=2\\sqrt{L/C}$', 'one repeated real root $s=-\\alpha$', '$i=(A_1+A_2t)e^{-\\alpha t}$'],
           ['(iii) Underdamped', '$\\alpha\\lt\\omega_0$, i.e. $R\\lt2\\sqrt{L/C}$', 'complex pair $-\\alpha\\pm j\\omega_d$', '$i=e^{-\\alpha t}(A_1\\cos\\omega_dt+A_2\\sin\\omega_dt)$, $\\omega_d=\\sqrt{\\omega_0^2-\\alpha^2}$']]),
    p('The constants $A_1,A_2$ come from $i(0)$ and $\\dfrac{di}{dt}(0)$ (which is $\\dfrac{v_L(0)}{L}$).'),
    p('<b>(iv) Sketches.</b> Overdamped: the current rises, peaks and falls back to zero without any oscillation, slowly. Critically damped: the fastest return to zero with no overshoot. Underdamped: a decaying sinusoid that crosses zero repeatedly, enclosed by the envelope $\\pm e^{-\\alpha t}$.'),
    fig('l6_damping_curves', 'The three damping cases for a series RLC circuit.'),
    fig('l6_root_locus', 'The roots move from the real axis to a complex pair as $R$ decreases.')))

# 6.2.2
R, L, C, V = 3000.0, 10.0, 200e-6, 50.0
a = R / (2 * L); w0 = 1 / math.sqrt(L * C)
s1 = -a + math.sqrt(a * a - w0 * w0); s2 = -a - math.sqrt(a * a - w0 * w0)
A = V / (L * (s1 - s2))
i = lambda t: A * (E ** (s1 * t) - E ** (s2 * t))
tm = math.log(s2 / s1) / (s1 - s2)
im = i(tm)
vv, ii, dt = 0.0, 0.0, 1e-5
for k in range(int(0.5 / dt)):
    di = (V - R * ii - vv) / L; dv = ii / C
    ii += di * dt; vv += dv * dt
close(ii, i(0.5), tol=2e-3)
Q('6.2.2', sol(
    steps(f'$\\alpha=\\dfrac{{R}}{{2L}}=\\dfrac{{3000}}{{20}}={g(a)}$ s$^{{-1}}$ and $\\omega_0=\\dfrac{{1}}{{\\sqrt{{LC}}}}=\\dfrac{{1}}{{\\sqrt{{10\\times200\\times10^{{-6}}}}}}={g(w0)}$ rad/s. $\\alpha\\gg\\omega_0$, so the circuit is heavily <b>overdamped</b>.',
          f'$s_{{1,2}}=-150\\pm\\sqrt{{150^2-{g(w0**2)}}}=-150\\pm{g(math.sqrt(a*a-w0*w0))}$, so $s_1={g(s1)}$ s$^{{-1}}$ and $s_2={g(s2)}$ s$^{{-1}}$.',
          '<b>(i) Current.</b> Initially the capacitor is uncharged and the inductor current is zero: $i(0)=0$. At $t=0^+$ the whole 50 V is across the inductor ($v_C=0$, $v_R=0$): $\\dfrac{di}{dt}(0)=\\dfrac VL=5$ A/s.',
          'With $i=A(e^{s_1t}-e^{s_2t})$ (this satisfies $i(0)=0$), the slope condition is $A(s_1-s_2)=V/L$:',
          f'$A=\\dfrac{{V}}{{L(s_1-s_2)}}=\\dfrac{{50}}{{10({g(s1-s2)})}}={g(A*1000)}\\ \\text{{mA}}$.',
          f'$$i(t)={g(A*1000)}\\left(e^{{{g(s1)}t}}-e^{{{g(s2)}t}}\\right)\\ \\text{{mA}},\\quad t\\gt0.$$',
          f'<b>(ii) Maximum.</b> Set $\\dfrac{{di}}{{dt}}=0$: $s_1e^{{s_1t}}=s_2e^{{s_2t}}\\Rightarrow t_m=\\dfrac{{\\ln(s_2/s_1)}}{{s_1-s_2}}=\\dfrac{{\\ln({g(s2/s1)})}}{{{g(s1-s2)}}}={g(tm*1000)}$ ms.',
          f'$i_{{max}}=i(t_m)={g(im*1000)}$ mA. Sketch: the current shoots up in about 17 ms (the fast time constant is $1/298=3.4$ ms), peaks at ${g(im*1000)}$ mA, and then decays slowly with the slow time constant $1/1.675=0.6$ s. A numerical integration of $L\\,di/dt+Ri+v_C=V$ confirms the values.'),
    ans(f'$i(t)={g(A*1000)}(e^{{{g(s1)}t}}-e^{{{g(s2)}t}})$ mA; maximum ${g(im*1000)}$ mA at $t={g(tm*1000)}$ ms'),
    fig('qb_rlc_over', 'Fast rise, slow decay: the overdamped current.')))

# 6.2.3
A1 = 2.4; A2 = 4 + 2 * A1
Q('6.2.3', sol(
    steps('Characteristic equation: $s^2+4s+4=0$, i.e. $(s+2)^2=0$. The roots are real and equal, $s_1=s_2=-2$, so the response is <b>critically damped</b> ($\\alpha=2=\\omega_0$, $R=2\\sqrt{L/C}$).',
          'General solution for repeated roots: $i(t)=(A_1+A_2t)e^{-2t}$.',
          '$i(0)=A_1=2.4$.',
          f'$\\dfrac{{di}}{{dt}}=(A_2-2A_1-2A_2t)e^{{-2t}}$, so $\\dfrac{{di}}{{dt}}(0)=A_2-2A_1=4\\Rightarrow A_2=4+2(2.4)={g(A2)}$.',
          f'$$i(t)=(2.4+{g(A2)}t)\\,e^{{-2t}}\\ \\text{{A}}.$$'),
    ans(f'Critically damped; $i(t)=(2.4+{g(A2)}t)e^{{-2t}}$ A')))
