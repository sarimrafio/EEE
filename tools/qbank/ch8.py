import math, cmath
from common import *
from ch3 import close

S3 = math.sqrt(3)
a120 = P(1, 120)

# 8.1.1
Q('8.1.1', sol(
    p('A <b>polyphase system</b> uses several ac voltages of the same frequency and magnitude, shifted in time from one another. The common one is three-phase: three sinusoids $120^\\circ$ apart, so that $v_a+v_b+v_c=0$ at every instant.'),
    table(['Advantage of three-phase', 'Why'],
          [['Constant power', 'For a balanced load the instantaneous power is $3V_pI_p\\cos\\theta$, a constant. A single-phase load pulses at twice the line frequency; the three-phase supply gives smooth torque and little vibration in motors.'],
           ['Less copper', 'For the same power, line voltage, line loss and distance, a three-phase 3-wire line needs only 75 % of the copper of a single-phase 2-wire line (the proof is below).'],
           ['Self-starting motors', 'The three phase currents create a rotating magnetic field, so induction motors start by themselves without extra starting windings or capacitors.'],
           ['Smaller, cheaper machines', 'A three-phase generator or motor gives more output (about 1.5 times) than a single-phase machine of the same frame size, with higher efficiency.'],
           ['Two voltage levels', 'A Y-connected supply gives both the phase voltage (for lighting and sockets) and the line voltage $\\sqrt3$ times larger (for heavy loads).'],
           ['Flexible connections', 'Y and delta connections, transformer banks and balanced loads can be mixed, and three-phase can be rectified to give a smoother dc.']]),
    p('<b>Copper saving.</b> Take the same load power $P$, load line voltage $V$ and power factor, and the same total line loss. Single-phase: $I_1=P/(V\\cos\\theta)$ in two wires. Three-phase: $I_3=P/(\\sqrt3V\\cos\\theta)$ in three wires. Equal loss means $2I_1^2R_1=3I_3^2R_3$, so $R_3=2R_1$ and each three-phase wire has half the cross-section. Total copper: $3\\left(\\tfrac12\\right)=1.5$ units against 2 units, i.e. 75 %.'),
    p('<b>Limitations.</b> More conductors and more complex switchgear and protection than single-phase; an unbalanced load (for example single-phase loads connected unequally) causes neutral current, voltage unbalance and heating in machines; a three-phase supply is not needed (and is not economical) for small domestic loads, which usually take one phase.'),
    fig('l8_waves', 'Three sinusoids $120^\\circ$ apart, always summing to zero.'),
    fig('l8_power_wave', 'The total power of a balanced three-phase load is constant.')))

# 8.1.2
Q('8.1.2', sol(
    p('Take a Y-connected generator with phase voltages (rms) of magnitude $E_p$ and sequence ABC, with $\\mathbf V_{AN}$ as the reference:'),
    p('$$\\mathbf V_{AN}=E_p\\angle0^\\circ,\\qquad \\mathbf V_{BN}=E_p\\angle-120^\\circ,\\qquad \\mathbf V_{CN}=E_p\\angle120^\\circ.$$'),
    p('The line voltage between A and B is the voltage from A to N plus N to B, i.e. $\\mathbf V_{AB}=\\mathbf V_{AN}-\\mathbf V_{BN}$ (KVL around the loop A–N–B).'),
    p('$$\\mathbf V_{AB}=E_p\\left(1\\angle0^\\circ-1\\angle-120^\\circ\\right)=E_p\\left[(1-(-\\tfrac12))+j(0-(-\\tfrac{\\sqrt3}2))\\right]=E_p\\left(\\tfrac32+j\\tfrac{\\sqrt3}2\\right).$$'),
    p(f'Magnitude: $|\\mathbf V_{{AB}}|=E_p\\sqrt{{\\left(\\tfrac32\\right)^2+\\left(\\tfrac{{\\sqrt3}}2\\right)^2}}=E_p\\sqrt{{\\tfrac94+\\tfrac34}}=E_p\\sqrt3$, and angle $\\tan^{{-1}}\\dfrac{{\\sqrt3/2}}{{3/2}}=\\tan^{{-1}}\\dfrac1{{\\sqrt3}}=30^\\circ$. So'),
    ans('$\\mathbf V_{AB}=\\sqrt3\\,E_p\\angle30^\\circ$: the line voltage is $\\sqrt3$ times the phase voltage and leads $\\mathbf V_{AN}$ by $30^\\circ$ (the same for $V_{BC}$ and $V_{CA}$).'),
    fig('l8_line_phase', 'Phasor subtraction: $V_{AB}=V_{AN}-V_{BN}$ is $\\sqrt3$ times longer than a phase voltage.')))
close(abs(1 - P(1, -120)), S3)

# 8.1.3
Q('8.1.3', sol(
    table(['', 'AC system', 'DC system'],
          [['Voltage change', 'Transformers raise and lower voltage cheaply and efficiently, so power is sent at high voltage and low current', 'Needs power-electronic converters (expensive); no simple transformer'],
           ['Generation', 'Rugged, cheap alternators; three-phase gives a rotating field', 'Generators need commutators or rectifiers and more maintenance'],
           ['Motors', 'Induction motors are simple, cheap and robust', 'Easy speed control (traction, cranes, elevators) but commutator wear'],
           ['Switching', 'Current crosses zero 100 or 120 times per second, so an arc is easier to extinguish', 'No natural zero: arcs are hard to interrupt, breakers are larger'],
           ['Transmission losses', 'Skin effect, inductive and capacitive reactance and reactive power add losses and limit cable length', 'No skin effect, no reactive power, no charging current: best for very long lines and undersea cables (HVDC)'],
           ['Storage and electronics', 'Cannot be stored directly; needs rectifiers for electronics and batteries', 'Batteries, solar panels and all electronics work in dc'],
           ['Synchronism', 'Frequency and phase of all generators must be matched', 'No synchronisation issue (links grids of different frequencies)']]),
    p('<b>Summary.</b> AC wins for generation and distribution because of the transformer; DC wins for storage, electronics and very long or underwater lines. Modern systems use both: ac grids with dc links and rectifier/inverter stations.')))

# 8.2.1
E = 120.0; Z = 20.0
th2, th3 = -120, 120
Van, Vbn, Vcn = P(E, 0), P(E, th2), P(E, th3)
Ian, Ibn, Icn = Van / Z, Vbn / Z, Vcn / Z
VL = S3 * E
close(abs(Van - Vbn), VL)
close(Ian + Ibn + Icn, 0, tol=1e-9)
Q('8.2.1', sol(
    p('The figure is a four-wire Y–Y system: a Y generator (120 V per phase) feeds three 20 Ω resistors connected in Y, with the load neutral joined to the generator neutral $N$.'),
    steps('<b>(i) Angles.</b> For sequence ABC, B lags A by $120^\\circ$ and C lags A by $240^\\circ$ (= leads by $120^\\circ$): $\\theta_2=-120^\\circ$ and $\\theta_3=+120^\\circ$.',
          '<b>(ii) Voltage across each phase impedance.</b> The load neutral is tied to the generator neutral and the lines have no impedance, so each load phase sees its source voltage: $\\mathbf V_{an}=120\\angle0^\\circ$ V, $\\mathbf V_{bn}=120\\angle-120^\\circ$ V, $\\mathbf V_{cn}=120\\angle120^\\circ$ V.',
          f'<b>(iii) Currents.</b> The loads are purely resistive (20 Ω), so each current is in phase with its voltage: $\\mathbf I_{{an}}=\\dfrac{{120\\angle0^\\circ}}{{20}}=6\\angle0^\\circ$ A, $\\mathbf I_{{bn}}=6\\angle-120^\\circ$ A, $\\mathbf I_{{cn}}=6\\angle120^\\circ$ A.',
          '<b>(iv) Line currents.</b> In a Y connection the line current equals the phase current, so $|I_L|=6$ A in each line. The neutral current is $\\mathbf I_N=\\mathbf I_{an}+\\mathbf I_{bn}+\\mathbf I_{cn}=0$ because the load is balanced.',
          f'<b>(v) Line voltages.</b> $|V_L|=\\sqrt3E_p=\\sqrt3(120)={g(VL)}$ V for each pair, e.g. $\\mathbf V_{{ab}}={tp(Van-Vbn)}$ V, $\\mathbf V_{{bc}}={tp(Vbn-Vcn)}$ V, $\\mathbf V_{{ca}}={tp(Vcn-Van)}$ V.'),
    ans(f'$\\theta_2=-120^\\circ$, $\\theta_3=120^\\circ$; phase voltages $120\\angle0^\\circ,\\,120\\angle-120^\\circ,\\,120\\angle120^\\circ$ V; phase and line currents $6\\angle0^\\circ,\\,6\\angle-120^\\circ,\\,6\\angle120^\\circ$ A (6 A); line voltages ${g(VL)}$ V'),
    fig('l8_y_connection', 'Y-connected source and load: line current = phase current, $V_L=\\sqrt3V_p$.')))

# 8.2.2
E = 120.0; Zp = 3 + 4j
Ian = P(E, 0) / Zp; Ibn = P(E, -120) / Zp; Icn = P(E, 120) / Zp
IN = Ian + Ibn + Icn
close(IN, 0, tol=1e-9)
Q('8.2.2', sol(
    p('The figure is a four-wire Y–Y system with a balanced load of $3\\ \\Omega+j4\\ \\Omega$ per phase ($Z=5\\angle53.13^\\circ\\ \\Omega$) and phase voltages of 120 V.'),
    steps('<b>(i)</b> For sequence ABC: $\\theta_2=-120^\\circ$, $\\theta_3=+120^\\circ$, so $\\mathbf E_{AN}=120\\angle0^\\circ$, $\\mathbf E_{BN}=120\\angle-120^\\circ$, $\\mathbf E_{CN}=120\\angle120^\\circ$ V.',
          f'<b>(ii) Line voltages.</b> $|E_{{AB}}|=|E_{{BC}}|=|E_{{CA}}|=\\sqrt3(120)={g(S3*120)}$ V (for example $\\mathbf E_{{AB}}={tp(P(120,0)-P(120,-120))}$ V).',
          f'<b>(iii) Line currents</b> (equal to the phase currents in a Y connection): $\\mathbf I_{{Aa}}=\\mathbf I_{{an}}=\\dfrac{{120\\angle0^\\circ}}{{5\\angle53.13^\\circ}}={tp(Ian)}$ A, $\\mathbf I_{{Bb}}=\\mathbf I_{{bn}}={tp(Ibn)}$ A, $\\mathbf I_{{Cc}}=\\mathbf I_{{cn}}={tp(Icn)}$ A. Each has magnitude 24 A.',
          f'<b>(iv) Neutral current.</b> $\\mathbf I_N=\\mathbf I_{{an}}+\\mathbf I_{{bn}}+\\mathbf I_{{cn}}={tr(Ian)}+({tr(Ibn)})+({tr(Icn)})={tr(IN)}$ A $=0$. Three equal-magnitude currents $120^\\circ$ apart always sum to zero, so a balanced load needs no neutral conductor.'),
    ans(f'$\\theta_2=-120^\\circ,\\ \\theta_3=120^\\circ$; $V_L={g(S3*120)}$ V; $I_{{Aa}}=24\\angle-53.13^\\circ$, $I_{{Bb}}=24\\angle-173.13^\\circ$, $I_{{Cc}}=24\\angle66.87^\\circ$ A; $I_N=0$'),
    fig('l8_yy_example', 'A balanced Y–Y system: the neutral current is zero.')))

# 8.2.3
def yy3(Za, Zb, Zc, ZL=10 + 8j):
    el = [('V', 'a0', '0', P(110, 0)), ('V', 'b0', '0', P(110, -120)), ('V', 'c0', '0', P(110, 120)),
          ('Z', 'a0', 'a1', Za), ('Z', 'b0', 'b1', Zb), ('Z', 'c0', 'c1', Zc),
          ('Z', 'a1', 'n', ZL), ('Z', 'b1', 'n', ZL), ('Z', 'c1', 'n', ZL)]
    V, cu = nodal(el)
    return [(V['a0'] - V['a1']) / Za, (V['b0'] - V['b1']) / Zb, (V['c0'] - V['c1']) / Zc]
bal = yy3(5 - 2j, 5 - 2j, 5 - 2j)
alt = yy3(5 + 2j, 5 - 2j, 5 - 2j)
Zt = 15 + 6j
close(bal[0], P(110, 0) / Zt); close(bal[1], P(110, -120) / Zt); close(sum(bal), 0, tol=1e-9)
Q('8.2.3', sol(
    note('The line impedance in line $a$ is hard to read in the scan: it looks like $5+j2\\ \\Omega$ but the other two lines are $5-j2\\ \\Omega$, and this question comes from a textbook problem with equal impedances in all three lines. It is taken as <b>$5-j2\\ \\Omega$ in all three lines</b> (balanced); the result if line $a$ really were $5+j2$ is given at the end.', 'warn', 'Reading the figure'),
    steps('The generator voltages are $\\mathbf E_{an}=110\\angle0^\\circ$, $\\mathbf E_{bn}=110\\angle-120^\\circ$, $\\mathbf E_{cn}=110\\angle120^\\circ$ V, there is no neutral wire, and the load is a balanced Y with $10+j8\\ \\Omega$ per phase. Because the whole system is balanced, the load star point is at the same potential as the generator star point, so one phase can be solved on its own (the single-phase equivalent).',
          f'Total impedance of one phase: $Z_T=(5-j2)+(10+j8)={tr(Zt)}\\ \\Omega={tp(Zt)}\\ \\Omega$.',
          f'$\\mathbf I_{{aA}}=\\dfrac{{110\\angle0^\\circ}}{{Z_T}}=\\dfrac{{110\\angle0^\\circ}}{{{tp(Zt)}}}={tp(bal[0])}$ A.',
          f'The other lines lag by $120^\\circ$ and $240^\\circ$: $\\mathbf I_{{bB}}={tp(bal[1])}$ A and $\\mathbf I_{{cC}}={tp(bal[2])}$ A. They sum to zero, so a neutral wire would carry nothing.',
          f'<b>If line $a$ were $5+j2\\ \\Omega$</b> (unbalanced), solving the three-wire circuit with the load star point floating (node-voltage method) gives $\\mathbf I_{{aA}}={tp(alt[0])}$ A, $\\mathbf I_{{bB}}={tp(alt[1])}$ A, $\\mathbf I_{{cC}}={tp(alt[2])}$ A.'),
    ans(f'$\\mathbf I_{{aA}}={tp(bal[0])}$ A, $\\mathbf I_{{bB}}={tp(bal[1])}$ A, $\\mathbf I_{{cC}}={tp(bal[2])}$ A'),
    ),
    flag='8.2.3: the line impedance in line a is hard to read (5+j2 or 5−j2); the balanced reading 5−j2 in all lines is used and the alternative is shown on the page.')

# 8.3.1
VLg = 150.0; Zph = 6 + 8j
Vab, Vbc, Vca = P(VLg, 0), P(VLg, -120), P(VLg, 120)
Iab, Ibc, Ica = Vab / Zph, Vbc / Zph, Vca / Zph
IA, IB, IC = Iab - Ica, Ibc - Iab, Ica - Ibc
close(abs(IA), 150 / 10 * S3)
Q('8.3.1', sol(
    note('The three voltages marked 150 V in the figure are the generator <b>line</b> voltages $E_{AB},E_{BC},E_{CA}$ (they are drawn between the lines). With no line impedance, these are the voltages across the delta load.', 'book', 'Reading the figure'),
    steps('<b>(i)</b> Sequence ABC: $\\theta_2=-120^\\circ$ ($E_{BC}=150\\angle-120^\\circ$ V) and $\\theta_3=+120^\\circ$ ($E_{CA}=150\\angle120^\\circ$ V).',
          f'<b>(ii) Phase currents of the Δ load.</b> Each load phase is $R+jX_L=6+j8=10\\angle53.13^\\circ\\ \\Omega$ and is connected directly across a line voltage:',
          f'$\\mathbf I_{{ab}}=\\dfrac{{150\\angle0^\\circ}}{{10\\angle53.13^\\circ}}={tp(Iab)}$ A, $\\mathbf I_{{bc}}={tp(Ibc)}$ A, $\\mathbf I_{{ca}}={tp(Ica)}$ A, each of magnitude 15 A.',
          f'<b>(iii) Line currents.</b> KCL at corner $a$: $\\mathbf I_{{Aa}}=\\mathbf I_{{ab}}-\\mathbf I_{{ca}}={tp(IA)}$ A. For a balanced delta $|I_L|=\\sqrt3\\,I_\\phi=\\sqrt3(15)={g(S3*15)}$ A, and the other line currents are $\\mathbf I_{{Bb}}={tp(IB)}$ A and $\\mathbf I_{{Cc}}={tp(IC)}$ A.'),
    ans(f'$\\theta_2=-120^\\circ$, $\\theta_3=120^\\circ$; $I_\\phi=15$ A; $I_L={g(S3*15)}$ A'),
    fig('l8_delta', 'Delta connection: $V_L=V_\\phi$ and $I_L=\\sqrt3I_\\phi$ (lagging by $30^\\circ$).')))

# 8.3.2
VLg = 208.0; Zd = 22.0
Vab, Vbc, Vca = P(VLg, 0), P(VLg, -120), P(VLg, 120)
Iab, Ibc, Ica = Vab / Zd, Vbc / Zd, Vca / Zd
IA = Iab - Ica
Ep = VLg / S3
close(abs(IA), S3 * abs(Iab))
Q('8.3.2', sol(
    note('The 208 V labels are again the generator line voltages $E_{AB},E_{BC},E_{CA}$ (drawn between the lines), so the generator phase voltage is $208/\\sqrt3$.', 'book', 'Reading the figure'),
    steps('<b>(i)</b> Sequence ABC: $\\theta_2=-120^\\circ$ and $\\theta_3=+120^\\circ$.',
          f'<b>(ii) Voltage across each Δ phase impedance</b> (equal to the line voltage): $\\mathbf V_{{ab}}=208\\angle0^\\circ$ V, $\\mathbf V_{{bc}}=208\\angle-120^\\circ$ V, $\\mathbf V_{{ca}}=208\\angle120^\\circ$ V.',
          f'<b>(iii) Phase currents</b> (22 Ω resistors): $\\mathbf I_{{ab}}=\\dfrac{{208\\angle0^\\circ}}{{22}}={tp(Iab)}$ A, $\\mathbf I_{{bc}}={tp(Ibc)}$ A, $\\mathbf I_{{ca}}={tp(Ica)}$ A.',
          f'<b>(iv) Line currents:</b> $|I_L|=\\sqrt3(9.455)={g(abs(IA))}$ A (for example $\\mathbf I_{{Aa}}=\\mathbf I_{{ab}}-\\mathbf I_{{ca}}={tp(IA)}$ A).',
          f'<b>(v) Generator phase voltage:</b> $E_\\phi=\\dfrac{{E_{{line}}}}{{\\sqrt3}}=\\dfrac{{208}}{{\\sqrt3}}={g(Ep)}$ V.'),
    ans(f'$\\theta_2=-120^\\circ,\\ \\theta_3=120^\\circ$; $V_\\phi=208$ V; $I_\\phi={g(abs(Iab))}$ A; $I_L={g(abs(IA))}$ A; generator phase voltage ${g(Ep)}$ V'),
    fig('l8_delta', 'Delta connection: each load phase sees the full line voltage.')))

# 8.3.3
Ep = 240.0; Zl = 1 + 2j; Zdel = 60 + 30j
Zy = Zdel / 3
IA3 = P(Ep, 0) / (Zl + Zy)
# cross-check by solving the real delta circuit
el = [('V', 'A', '0', P(Ep, 0)), ('V', 'B', '0', P(Ep, -120)), ('V', 'C', '0', P(Ep, 120)),
      ('Z', 'A', 'a', Zl), ('Z', 'B', 'b', Zl), ('Z', 'C', 'c', Zl),
      ('Z', 'a', 'b', Zdel), ('Z', 'b', 'c', Zdel), ('Z', 'c', 'a', Zdel)]
Vn, _ = nodal(el)
IAn = (P(Ep, 0) - Vn['a']) / Zl
Iab3 = (Vn['a'] - Vn['b']) / Zdel
close(IAn, IA3); close(abs(Iab3), abs(IA3) / S3)
Q('8.3.3', sol(
    steps(f'<b>(a) Δ to Y.</b> For a balanced delta, $Z_Y=\\dfrac{{Z_\\Delta}}3=\\dfrac{{60+j30}}3={tr(Zy)}\\ \\Omega$.',
          f'<b>(b) Line current.</b> Use the single-phase (per-phase) equivalent with the generator phase voltage $240\\angle0^\\circ$ V and total impedance $Z_T=Z_l+Z_Y=(1+j2)+(20+j10)={tr(Zl+Zy)}\\ \\Omega={tp(Zl+Zy)}\\ \\Omega$: $\\mathbf I_A=\\dfrac{{240\\angle0^\\circ}}{{Z_T}}={tp(IA3)}$ A, so $|I_L|={g(abs(IA3))}$ A. (The other lines carry the same magnitude, shifted by $\\mp120^\\circ$.)',
          f'<b>(c) Delta phase current.</b> In a balanced delta $I_\\phi=\\dfrac{{I_L}}{{\\sqrt3}}={g(abs(IA3))}/\\sqrt3={g(abs(Iab3))}$ A, leading the line current $\\mathbf I_A$ by $30^\\circ$: $\\mathbf I_{{ab}}={tp(Iab3)}$ A. A direct solution of the original delta circuit (node-voltage method) gives the same values.',
          f'Check: the voltage across the delta load is $|V_{{ab}}|=I_\\phi|Z_\\Delta|={g(abs(Iab3)*abs(Zdel))}$ V, a little below the line voltage $\\sqrt3(240)={g(S3*240)}$ V because of the voltage drop in the lines.'),
    ans(f'$Z_Y={tr(Zy)}\\ \\Omega$; $I_L={g(abs(IA3))}$ A ($\\mathbf I_A={tp(IA3)}$ A); $I_\\phi={g(abs(Iab3))}$ A')))
