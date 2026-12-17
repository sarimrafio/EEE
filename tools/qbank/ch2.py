import math
from common import *

W377 = 377
SQ2 = math.sqrt(2)


def sn(zrms, w='377t', d=4):
    """time function from an rms phasor: sqrt2*|Z| sin(w + angle)"""
    r, a = pol(zrms)
    sg = '+' if a >= 0 else '-'
    return f'{g(SQ2*r, d)}\\sin({w}{sg}{g(abs(a), d)}^\\circ)'


def series_block(R, XL, XC, E, w=377, who=''):
    Z = complex(R, XL - XC)
    I = E / Z
    return Z, I, I * R, I * 1j * XL, I * (-1j) * XC


# ---------------------------------------------------------------- 2.1 series
E = 50
Z, I, VR, VL, VC = series_block(4, 6, 10, E)
C = 1 / (377 * 10) * 1e6; Lh = 6 / 377 * 1e3
Q('2.1.1', sol(
    p('The source $e=70.7\\sin377t$ has peak 70.7 V, so the rms phasor is $E=70.7/\\sqrt2=50\\angle0^\\circ$ V.'),
    steps(f'$Z_T=R+jX_L-jX_C=4+j6-j10=4-j4={tp(Z)}\\ \\Omega$.',
          '<b>Impedance diagram:</b> draw $R=4$ along the positive real axis and the net reactance $X_L-X_C=-4$ downward; $Z_T$ is the hypotenuse at $-45^\\circ$ (capacitive).',
          f'$X_C=\\dfrac1{{\\omega C}}\\Rightarrow C=\\dfrac1{{377(10)}}={g(C)}\\ \\mu$F, and $X_L=\\omega L\\Rightarrow L=\\dfrac6{{377}}={g(Lh)}$ mH.',
          f'$I=E/Z_T=\\dfrac{{50\\angle0^\\circ}}{{{tp(Z)}}}={tp(I)}$ A. $V_R=IR={tp(VR)}$ V, $V_L=I(jX_L)={tp(VL)}$ V, $V_C=I(-jX_C)={tp(VC)}$ V.',
          '<b>Phasor diagram:</b> $I$ leads $E$ by $45^\\circ$. $V_R$ is in phase with $I$, $V_L$ is $90^\\circ$ ahead of it, $V_C$ is $90^\\circ$ behind. $V_L$ and $V_C$ nearly cancel: $V_L+V_C$ has length $88.39-53.03=35.36$ V.'),
    ans(f'$Z_T={tp(Z)}\\ \\Omega$; $C={g(C)}\\ \\mu$F; $L={g(Lh)}$ mH; $I={tp(I)}$ A.'),
    fig('l2_series_circuit', 'Series RLC: the reactances partly cancel, so the net reactance decides the phase.')))

E = P(20, 40)
R = 30; XL = 0.4 * 377; XC = 1 / (377 * 4e-6)
Z = complex(R, XL - XC); I = E / Z
VR = I * R; VL = I * 1j * XL; VC = -I * 1j * XC
Pp = abs(I) ** 2 * R; pf = R / abs(Z)
def rlc_steps(label_L='$L_1+L_2$'):
    pass
Q('2.1.2', sol(
    p('The two 0.2 H inductors are in series, so the total inductance is $L=0.4$ H. The rms phasor is $E=20\\angle40^\\circ$ V and $\\omega=377$ rad/s.'),
    steps(f'$X_L=\\omega L=377(0.4)={g(XL)}\\ \\Omega$ and $X_C=\\dfrac1{{\\omega C}}=\\dfrac1{{377(4\\times10^{{-6}})}}={g(XC)}\\ \\Omega$.',
          f'$Z_T=30+j({g(XL)}-{g(XC)})={tr(Z)}={tp(Z)}\\ \\Omega$ (capacitive).',
          f'<b>(a)</b> $I=E/Z_T={tp(I)}$ A. $V_R=IR={tp(VR)}$ V; $V_L={tp(VL)}$ V; $V_C={tp(VC)}$ V.',
          f'<b>(b)</b> $F_p=\\cos\\theta=R/|Z_T|=30/{g(abs(Z))}={g(pf)}$ <b>leading</b> (capacitive circuit: current leads).',
          f'<b>(c)</b> $P=I^2R=({g(abs(I))})^2(30)={g(Pp)}$ W. Check: $EI\\cos\\theta=20({g(abs(I))})({g(pf)})={g(20*abs(I)*pf)}$ W.',
          f'<b>(d)</b> Phasor diagram: $I$ at ${g(pol(I)[1])}^\\circ$ (it leads $E$ by ${g(abs(pol(Z)[1]))}^\\circ$), $V_R$ along $I$, $V_L$ $90^\\circ$ ahead of it, $V_C$ $90^\\circ$ behind it and much longer than $V_L$; their sum is $E$.'),
    ans(f'$I={tp(I)}$ A, $V_R={tp(VR)}$ V, $V_L={tp(VL)}$ V, $V_C={tp(VC)}$ V; $F_p={g(pf)}$ leading; $P={g(Pp)}$ W.')))

E = 100; Z = complex(8, 6); I = E / Z; VR = I * 8; VL = I * 6j
Pp = abs(I) ** 2 * 8
Q('2.1.3', sol(
    steps(f'<b>(a)</b> $Z_T=R+jX_L=8+j6={tp(Z)}\\ \\Omega$.',
          f'<b>(b)</b> $I=E/Z_T=\\dfrac{{100\\angle0^\\circ}}{{{tp(Z)}}}={tp(I)}$ A. $V_R=IR={tp(VR)}$ V, $V_L=I(jX_L)={tp(VL)}$ V.',
          '<b>(c)</b> Phasor diagram: $I$ lags $E$ by $36.87^\\circ$; $V_R$ is along $I$; $V_L$ is $90^\\circ$ ahead of $I$. $V_R\\perp V_L$ and $\\sqrt{80^2+60^2}=100=E$.',
          f'<b>(d)</b> $P=I^2R=(10)^2(8)={g(Pp)}$ W.',
          f'<b>(e)</b> $F_p=\\cos36.87^\\circ=R/|Z|=0.8$ <b>lagging</b> (inductive).',
          f'<b>(f)</b> $\\omega=2\\pi(60)=377$ rad/s. $e={g(100*SQ2)}\\sin377t$, $i={g(10*SQ2)}\\sin(377t-36.87^\\circ)$ A, $v_R={g(80*SQ2)}\\sin(377t-36.87^\\circ)$ V, $v_L={g(60*SQ2)}\\sin(377t+53.13^\\circ)$ V.',
          '<b>(g)</b> Plot the four sines on one axis: $e$ is the tallest (141.4 V), then $v_R$ (113.1 V), $v_L$ (84.9 V), and $i$ (14.14 A, drawn on its own scale). $i$ and $v_R$ are in phase and lag $e$; $v_L$ leads $i$ by $90^\\circ$.'),
    ans(f'$Z_T=10\\angle36.87^\\circ\\ \\Omega$, $I=10\\angle-36.87^\\circ$ A, $P=800$ W, $F_p=0.8$ lagging.'),
    fig('l2_series_circuit', 'A series circuit: one current for every element.')))

E = 20; Rr = 10; XL = 0.1 * 377; XC = 1 / (377 * 100e-6)
Z = complex(Rr, XL - XC); I = E / Z
VR = I * Rr; VL = I * 1j * XL; VC = -I * 1j * XC; Pp = abs(I) ** 2 * Rr; pf = Rr / abs(Z)
Q('2.1.4', sol(
    p('Series elements add: $R=6+4=10\\ \\Omega$, $L=0.05+0.05=0.1$ H, and two equal 200 µF capacitors in series give $C=100\\ \\mu$F. The source is $e=\\sqrt2(20)\\sin377t$, so $E=20\\angle0^\\circ$ V.'),
    steps(f'$X_L=377(0.1)={g(XL)}\\ \\Omega$, $X_C=\\dfrac1{{377(100\\times10^{{-6}})}}={g(XC)}\\ \\Omega$.',
          f'$Z_T=10+j({g(XL)}-{g(XC)})={tr(Z)}={tp(Z)}\\ \\Omega$ (inductive, since $X_L\\gt X_C$).',
          f'<b>(a)</b> $I=E/Z_T={tp(I)}$ A. $V_R={tp(VR)}$ V, $V_L={tp(VL)}$ V, $V_C={tp(VC)}$ V.',
          f'<b>(b)</b> $F_p=10/{g(abs(Z))}={g(pf)}$ <b>lagging</b>.',
          f'<b>(c)</b> $P=I^2R=({g(abs(I))})^2(10)={g(Pp)}$ W.',
          '<b>(d)</b> Phasor diagram: $E$ reference; $I$ lags by the angle of $Z_T$; $V_R\\parallel I$; $V_L$ is $90^\\circ$ ahead; $V_C$ is $90^\\circ$ behind and shorter than $V_L$.'),
    ans(f'$I={tp(I)}$ A, $V_R={tp(VR)}$ V, $V_L={tp(VL)}$ V, $V_C={tp(VC)}$ V; $F_p={g(pf)}$ lagging; $P={g(Pp)}$ W.')))

Q('2.1.5', sol(
    p('Same circuit as 2.1.4 (the 2021 paper): $R=10\\ \\Omega$, $X_L=37.7\\ \\Omega$, $X_C=26.53\\ \\Omega$, $E=20\\angle0^\\circ$ V.'),
    steps(f'(i) $Z_T={tp(Z)}\\ \\Omega$, $I={tp(I)}$ A, $V_R={tp(VR)}$ V, $V_L={tp(VL)}$ V, $V_C={tp(VC)}$ V.',
          f'(ii) $F_p={g(pf)}$ lagging.',
          f'(iii) $P=I^2R={g(Pp)}$ W.',
          f'(iv) Phasor sum: $V_R+V_L+V_C={tr(VR+VL+VC)}$. This equals ${tr(complex(E,0))}$ — the input voltage $E=20\\angle0^\\circ$ V ✓.',
          f'(v) Voltage divider: $V_R=E\\dfrac{{R}}{{Z_T}}=20\\dfrac{{10}}{{{tp(Z)}}}={tp(E*Rr/Z)}$ V and $V_C=E\\dfrac{{-jX_C}}{{Z_T}}={tp(E*(-1j*XC)/Z)}$ V, the same as before.'),
    ans(f'$V_R={tp(VR)}$ V and $V_C={tp(VC)}$ V from the divider rule.')))

# 2.1.6 peak phasors
Vs = P(100, 30); Z = complex(100, 150 - 50); I = Vs / Z
VR = I * 100; VL = I * 150j; VC = -I * 50j
Q('2.1.6', sol(
    steps('Phasors here are <b>peak</b> values, with $v_s=100\\cos(500t+30^\\circ)$ as the reference cosine: $V_s=100\\angle30^\\circ$ V and $\\omega=500$ rad/s.',
          '$X_L=\\omega L=500(0.3)=150\\ \\Omega$, $X_C=\\dfrac1{\\omega C}=\\dfrac1{500(40\\times10^{-6})}=50\\ \\Omega$.',
          f'$Z=100+j150-j50=100+j100={tp(Z)}\\ \\Omega$.',
          f'$I=V_s/Z={tp(I)}$ A, i.e. $i(t)={g(abs(I))}\\cos(500t{pol(I)[1]:+.0f}^\\circ)$ A.',
          f'$V_R=100\\,I={tp(VR)}$ V, $V_L=j150\\,I={tp(VL)}$ V, $V_C=-j50\\,I={tp(VC)}$ V.',
          'Check by KVL: $V_R+V_L+V_C=V_s$.'),
    ans(f'$i={g(abs(I))}\\cos(500t-15^\\circ)$ A; $V_R={tp(VR)}$, $V_L={tp(VL)}$, $V_C={tp(VC)}$ V (peak).'),
    p('<i>Phasor diagram.</i> $I$ at $-15^\\circ$; $V_R$ along $I$ (70.7 V); $V_L$ at $+75^\\circ$ (106.1 V); $V_C$ at $-105^\\circ$ (35.4 V). $V_L$ and $V_C$ point opposite ways, leaving a net $70.7$ V at $+75^\\circ$, which with $V_R$ adds to $V_s$.')))

Zc = complex(1.5 + 1, 8); I = 110 / Zc; VLc = I * complex(1, 8); VRc = I * 1.5
Q('2.1.7', sol(
    steps(f'(i) $Z_T=R+Z_{{coil}}=1.5+(1+j8)=2.5+j8={tp(Zc)}\\ \\Omega$.',
          f'(ii) Taking $E=110\\angle0^\\circ$ V: $I=E/Z_T={tp(I)}$ A. The current lags the supply by $72.65^\\circ$.',
          f'(iii) $V_L=I(1+j8)={tp(VLc)}$ V and $V_R=I(1.5)={tp(VRc)}$ V. Check: $V_L+V_R={tr(VLc+VRc)}\\approx110$ V.',
          'Phasor diagram: $E$ along the axis, $I$ at $-72.65^\\circ$, $V_R$ along $I$ (short, 19.7 V), $V_L$ at $+10.2^\\circ$ (long, 105.8 V).'),
    ans(f'$Z_T={tr(Zc)}={tp(Zc)}\\ \\Omega$; $I={tp(I)}$ A; $V_L={tp(VLc)}$ V; $V_R={tp(VRc)}$ V.')))

Q('2.1.8', sol(
    p('No element values are printed with this question, so the answer is the general method. For a series RLC circuit with source $E$:'),
    steps('Total impedance: $Z_T=R+j\\omega L+\\dfrac1{j\\omega C}=R+j\\left(X_L-X_C\\right)$.',
          'Phase angle: $\\theta=\\tan^{-1}\\!\\left(\\dfrac{X_L-X_C}{R}\\right)$. It is the angle by which the voltage leads the current.',
          'If $X_L\\gt X_C$: $\\theta\\gt0$, the circuit is <b>inductive</b> and the current lags. If $X_C\\gt X_L$: $\\theta\\lt0$, <b>capacitive</b>, current leads. If $X_L=X_C$: $\\theta=0$, <b>resonance</b>, $Z_T=R$ and the current is largest.',
          'Then $I=E/Z_T$, $V_R=IR$, $V_L=IjX_L$, $V_C=-IjX_C$, $F_p=\\cos\\theta=R/|Z_T|$ and $P=I^2R$.'),
    ans('$\\theta=\\tan^{-1}\\dfrac{\\omega L-1/\\omega C}{R}$. A numerical example is Q 2.1.9 below.')),
    flag='2.1.8: the printed question gives no component values, so only the general method is shown (Q 2.1.9 is a numerical example).')

R = 4; XL = 2 * math.pi * 50 * 0.08; XC = 1 / (2 * math.pi * 50 * 8e-6)
Z = complex(R, XL - XC); I = 240 / Z; Pp = abs(I) ** 2 * R; f0 = 1 / (2 * math.pi * math.sqrt(0.08 * 8e-6)); Qf = math.sqrt(0.08 / 8e-6) / R
Q('2.1.9', sol(
    steps(f'$X_L=2\\pi(50)(0.08)={g(XL)}\\ \\Omega$ and $X_C=\\dfrac1{{2\\pi(50)(8\\times10^{{-6}})}}={g(XC)}\\ \\Omega$.',
          f'(i) $Z={tr(Z)}={tp(Z)}\\ \\Omega$.',
          f'(ii) $I=V/|Z|=240/{g(abs(Z))}={g(abs(I))}$ A.',
          f'(iii) $\\varphi=\\tan^{{-1}}\\dfrac{{X_L-X_C}}{{R}}=\\tan^{{-1}}\\dfrac{{{g(XL-XC)}}}{{4}}={g(pol(Z)[1])}^\\circ$: the current <b>leads</b> the voltage by ${g(abs(pol(Z)[1]))}^\\circ$ (strongly capacitive).',
          f'(iv) $F_p=\\cos\\varphi=R/|Z|={g(R/abs(Z))}$ leading.',
          f'(v) $P=I^2R=({g(abs(I))})^2(4)={g(Pp)}$ W.',
          f'(vi) Resonance: $f_0=\\dfrac1{{2\\pi\\sqrt{{LC}}}}={g(f0)}$ Hz, and $Q=\\dfrac{{1}}{{R}}\\sqrt{{\\dfrac LC}}=\\dfrac{{1}}{{4}}\\sqrt{{\\dfrac{{0.08}}{{8\\times10^{{-6}}}}}}={g(Qf)}$.'),
    ans(f'$|Z|={g(abs(Z))}\\ \\Omega$; $I={g(abs(I))}$ A; $\\varphi=-{g(abs(pol(Z)[1]))}^\\circ$ (current leads); $F_p={g(R/abs(Z))}$; $P={g(Pp)}$ W; $Q={g(Qf)}$.')))

# ---------------------------------------------------------------- 2.2
E = 120
Zr = complex(3300, 30000 - 10000); Ztot = 4700 + Zr
V1 = E * Zr / Ztot
Z2 = complex(3300, -10000); V2 = E * Z2 / Ztot
Q('2.2.1', sol(
    p('Series chain from the source: 4.7 kΩ (R), then the 30 kΩ inductive reactance, then 3.3 kΩ (R) and the 10 kΩ capacitive reactance. $V_1$ is taken after the 4.7 kΩ resistor, $V_2$ after the inductor.'),
    steps(f'Everything to the right of the 4.7 kΩ: $Z_a=j30\\text{{k}}+3.3\\text{{k}}-j10\\text{{k}}=3.3\\text{{k}}+j20\\text{{k}}={tp(Zr/1000)}\\ \\text{{k}}\\Omega$.',
          f'$Z_T=4.7+3.3+j20=8+j20={tp(Ztot/1000)}\\ \\text{{k}}\\Omega$.',
          f'$V_1=E\\dfrac{{Z_a}}{{Z_T}}=120\\angle0^\\circ\\dfrac{{{tp(Zr/1000)}}}{{{tp(Ztot/1000)}}}={tp(V1)}$ V.',
          f'Below the inductor: $Z_b=3.3\\text{{k}}-j10\\text{{k}}={tp(Z2/1000)}\\ \\text{{k}}\\Omega$, so $V_2=E\\dfrac{{Z_b}}{{Z_T}}={tp(V2)}$ V.'),
    ans(f'$V_1={tp(V1)}$ V, $V_2={tp(V2)}$ V')))

I = P(20, 40); I1 = I * 80j / (22 + 80j); I2 = I * 22 / (22 + 80j)
Q('2.2.2', sol(
    steps('The 22 Ω resistor is in parallel with the two inductors, which are in series: $Z_2=j60+j20=j80\\ \\Omega$.',
          f'Current divider: $I_1=I\\dfrac{{Z_2}}{{Z_1+Z_2}}=20\\angle40^\\circ\\dfrac{{j80}}{{22+j80}}={tp(I1)}$ A.',
          f'$I_2=I\\dfrac{{Z_1}}{{Z_1+Z_2}}=20\\angle40^\\circ\\dfrac{{22}}{{22+j80}}={tp(I2)}$ A.',
          f'Check: $I_1+I_2={tp(I1+I2)}$ A ✓.'),
    ans(f'$I_1={tp(I1)}$ A, $I_2={tp(I2)}$ A')))

# ---------------------------------------------------------------- 2.3 parallel
Y = 1 / 10 - 1j / 20
Q('2.3.1', sol(
    steps('For parallel elements admittances add: $Y_T=Y_R+Y_L$.',
          '$Y_R=\\dfrac1{10}=0.1$ S and $Y_L=\\dfrac1{jX_L}=\\dfrac1{j20}=-j0.05$ S.',
          f'$Y_T=0.1-j0.05={tp(Y)}$ S.'),
    ans(f'$Y_T={tr(Y)}\\ \\mathrm{{S}}={tp(Y)}\\ \\mathrm{{S}}$ (inductive: negative susceptance)')))

Y = 1 / 22 + 1 / 2.2 + 1j / 6; Zt = 1 / Y
Q('2.3.2', sol(
    steps('$G_{22}=1/22=0.04545$ S, $G_{2.2}=1/2.2=0.4545$ S, and the capacitor $Y_C=\\dfrac1{-j6}=+j0.1667$ S.',
          f'$Y_T=(0.04545+0.4545)+j0.1667={tr(Y)}={tp(Y)}$ S.',
          f'$Z_T=1/Y_T={tp(Zt)}\\ \\Omega$.'),
    ans(f'$Y_T={tp(Y)}$ S, $Z_T={tp(Zt)}\\ \\Omega$. Conductance $G=0.5$ S; susceptance $B=+0.1667$ S (capacitive).')))

Y = 1 / 1.2 - 1j / 2 + 1j / 5; Zt = 1 / Y
Is = P(3 / SQ2, 60); E_ = Is * Zt
IR = E_ / 1.2; IL = E_ / 2j; IC = E_ / (-5j)
Pp = abs(E_) ** 2 / 1.2; pf = Y.real / abs(Y)
Q('2.3.3', sol(
    p('The source is $i_s=3\\sin(377t+60^\\circ)$ A, so the rms phasor is $I_s=\\dfrac{3}{\\sqrt2}\\angle60^\\circ=2.121\\angle60^\\circ$ A.'),
    steps(f'(i) $Y_T=\\dfrac1R+\\dfrac1{{jX_L}}+\\dfrac1{{-jX_C}}=0.8333-j0.5+j0.2={tr(Y)}={tp(Y)}$ S. $Z_T=1/Y_T={tp(Zt)}\\ \\Omega$.',
          '(ii) <i>Admittance diagram</i>: $G=0.8333$ along the real axis, net susceptance $-0.3$ (inductive) downward. <i>Impedance diagram</i>: $Z_T$ at $+19.8^\\circ$ (inductive).',
          f'(iii) $C=\\dfrac1{{\\omega X_C}}=\\dfrac1{{377(5)}}={g(1e6/(377*5))}\\ \\mu$F and $L=\\dfrac{{X_L}}{{\\omega}}=\\dfrac2{{377}}={g(2/377*1000)}$ mH.',
          f'(iv) $E=I_sZ_T={tp(E_)}$ V. $I_R=E/R={tp(IR)}$ A, $I_L=E/(jX_L)={tp(IL)}$ A, $I_C=E/(-jX_C)={tp(IC)}$ A.',
          f'(v) Phasor diagram: $E$ is the reference for the three branch currents. $I_R$ is in phase with $E$, $I_L$ is $90^\\circ$ behind, $I_C$ is $90^\\circ$ ahead; $I_s=I_R+I_L+I_C$ (check: ${tp(IR+IL+IC)}$ A).',
          f'(vi) $P=E^2/R=({g(abs(E_))})^2/1.2={g(Pp)}$ W.',
          f'(vii) $F_p=G/|Y_T|=0.8333/{g(abs(Y))}={g(pf)}$ <b>lagging</b> (net inductive).',
          f'(viii) $e={sn(E_,"377t")}$ V, $i_R={sn(IR,"377t")}$ A, $i_L={sn(IL,"377t")}$ A, $i_C={sn(IC,"377t")}$ A, $i_s=3\\sin(377t+60^\\circ)$ A.',
          '(ix) Plot these on one axis: $e$ and $i_R$ coincide in phase; $i_L$ is a quarter-cycle behind, $i_C$ a quarter-cycle ahead.'),
    ans(f'$Y_T={tp(Y)}$ S, $Z_T={tp(Zt)}\\ \\Omega$, $E={tp(E_)}$ V, $P={g(Pp)}$ W, $F_p={g(pf)}$ lagging.'),
    fig('l2_parallel_circuit', 'Parallel R, L, C branches across one voltage.')),
    flag='2.3.3(iv): the exact list of currents is hard to read in the scan; the three branch currents and the source current are given.')

# ---------------------------------------------------------------- 2.4 series-parallel
# 2.4.1
Zab = par(2, 3); Zbc = par(complex(0, 6 - 9), complex(0, -2)); Zleg = Zab + Zbc
ZT = par(10, Zleg); E = 50; I = E / ZT
Q('2.4.1', sol(
    p('Label the three corner nodes $A$ (top, source +), $B$ (centre) and $C$ (bottom, source −, ground). The 50 V source is across $A$–$C$.'),
    steps(f'Between $A$ and $B$ the two resistors are in parallel: $2\\parallel3=\\dfrac{{2\\cdot3}}{{5}}={g(Zab)}\\ \\Omega$.',
          f'Between $B$ and $C$: the branch $X_L=6$ in series with $X_{{C_1}}=9$ is $j6-j9=-j3\\ \\Omega$; this is in parallel with $X_{{C_2}}=-j2$: $\\dfrac{{(-j3)(-j2)}}{{-j3-j2}}=-j1.2\\ \\Omega$.',
          f'The path $A\\to B\\to C$ is $1.2-j1.2={tp(Zleg)}\\ \\Omega$; it is in parallel with $R_3=10\\ \\Omega$ between $A$ and $C$.',
          f'$Z_T=10\\parallel(1.2-j1.2)={tp(ZT)}\\ \\Omega$.',
          f'$I=E/Z_T=\\dfrac{{50\\angle0^\\circ}}{{{tp(ZT)}}}={tp(I)}$ A.'),
    ans(f'$I={tp(I)}$ A'),
    note('The circuit is a "crossed" network. It was read as: $R_1$ and $R_2$ both join $A$ to $B$; $X_L+X_{C_1}$ and $X_{C_2}$ both join $B$ to $C$; $R_3$ joins $A$ to $C$.', 'book', 'Reading the figure')))

# 2.4.2  symbolic + numeric run with assumption
w = 1000.0; XL1 = w * 0.1; XC = 1 / (w * 1e-6); XL2 = w * 0.2
Zp = par(complex(0, -XC), complex(0, XL2)); ZT = 300 + 1j * XL1 + Zp; E = 100
Is = E / ZT; Vab = Is * (1j * XL1 + Zp); V1 = Is * Zp; Pp = abs(Is) ** 2 * 300; pf = 300 / abs(ZT); YT = 1 / ZT
Q('2.4.2', sol(
    note('The source voltage and frequency are not shown in the scan. The method is shown with symbols, and a worked numerical run uses <b>assumed</b> values $E=100\\angle0^\\circ$ V and $\\omega=1000$ rad/s. Substitute the values from your paper.', 'warn', 'Missing data'),
    steps('<b>(i)</b> $Z_p=(-jX_C)\\parallel(jX_{L2})$ is the parallel $C$–$L_2$ pair; $Z_T=R_1+jX_{L1}+Z_p$, $Y_T=1/Z_T$.',
          f'With the assumed values: $X_{{L1}}=\\omega L_1={g(XL1)}\\ \\Omega$, $X_C=1/\\omega C={g(XC)}\\ \\Omega$, $X_{{L2}}={g(XL2)}\\ \\Omega$. $Z_p=\\dfrac{{(-j{g(XC)})(j{g(XL2)})}}{{j{g(XL2)}-j{g(XC)}}}=j{g(Zp.imag)}\\ \\Omega$ (inductive because $X_{{L2}}\\lt X_C$).',
          f'$Z_T=300+j{g(XL1)}+j{g(Zp.imag)}={tr(ZT)}={tp(ZT)}\\ \\Omega$, $Y_T={tp(YT)}$ S.',
          f'<b>(ii)</b> $I_s=E/Z_T={tp(Is)}$ A.',
          f'<b>(iii)</b> $V_{{ab}}$ is the voltage after $R_1$: $V_{{ab}}=I_s(jX_{{L1}}+Z_p)={tp(Vab)}$ V. $V_1$ is across $L_2$ (and $C$): $V_1=I_sZ_p={tp(V1)}$ V.',
          f'<b>(iv)</b> $P=I_s^2R_1=({g(abs(Is))})^2(300)={g(Pp)}$ W.',
          f'<b>(v)</b> $F_p=R_1/|Z_T|=300/{g(abs(ZT))}={g(pf)}$ <b>lagging</b>.'),
    ans('General: $Z_T=R_1+j\\omega L_1+\\dfrac{j\\omega L_2/(j\\omega C)}{j\\omega L_2+1/(j\\omega C)}$. Numerical run (assumed values) as above.')),
    flag='2.4.2: the source value and the frequency are missing from the scan; the symbolic method is given and a run with assumed E = 100∠0° V, ω = 1000 rad/s.')

E = 100; Z1 = complex(9, -7); Z2 = complex(8, 6); Zp = par(Z1, Z2); ZT = 4 + Zp; I = E / ZT
Q('2.4.3', sol(
    steps(f'The two branches are in parallel: $Z_1=R_2-jX_C=9-j7={tp(Z1)}$ and $Z_2=jX_L+R_3=8+j6={tp(Z2)}$ $\\Omega$.',
          f'$Z_1\\parallel Z_2=\\dfrac{{Z_1Z_2}}{{Z_1+Z_2}}={tp(Zp)}={tr(Zp)}\\ \\Omega$.',
          f'$Z_T=R_1+Z_1\\parallel Z_2=4+{tr(Zp)}={tr(ZT)}={tp(ZT)}\\ \\Omega$.',
          f'$I=E/Z_T=\\dfrac{{100\\angle0^\\circ}}{{{tp(ZT)}}}={tp(I)}$ A.'),
    ans(f'$I={tp(I)}$ A')))

E = P(120, 60); Va = E * 4j / (3 + 4j); Vb = E * 7j / (7j - 13j); Vab = Va - Vb
Q('2.4.4', sol(
    steps('Each side is a voltage divider across $E$ (their bottom ends are both at ground).',
          f'Left: $V_a=E\\dfrac{{jX_{{L1}}}}{{R_1+jX_{{L1}}}}=120\\angle60^\\circ\\dfrac{{j4}}{{3+j4}}={tp(Va)}$ V.',
          f'Right: $V_b=E\\dfrac{{jX_{{L2}}}}{{jX_{{L2}}-jX_C}}=120\\angle60^\\circ\\dfrac{{j7}}{{-j6}}={tp(Vb)}$ V.',
          f'$V_{{ab}}=V_a-V_b={tr(Va)}-({tr(Vb)})={tp(Vab)}$ V.'),
    ans(f'$V_{{ab}}={tp(Vab)}$ V')))

E = 60; Z1 = complex(2, 1); Z2 = 3; Z3 = complex(16, 15 - 7)
Y = 1 / Z1 + 1 / Z2 + 1 / Z3; ZT = 1 / Y; I1 = E / Z1; I2 = E / Z2; I3 = E / Z3; Is = E / ZT; pf = ZT.real / abs(ZT)
Q('2.4.5', sol(
    p('Three branches across $E=60\\angle0^\\circ$ V: (1) $R_1+jX_{L1}=2+j1$; (2) $R_2=3$; (3) $R_3-jX_C+jX_{L2}=16-j7+j15=16+j8$.'),
    steps(f'(i) $Y_T=\\dfrac1{{2+j1}}+\\dfrac13+\\dfrac1{{16+j8}}={tr(1/Z1)}+0.3333+({tr(1/Z3)})={tr(Y)}={tp(Y)}$ S, so $Z_T=1/Y_T={tp(ZT)}\\ \\Omega$.',
          f'(ii) $I_1=E/Z_1={tp(I1)}$ A; $I_2=E/Z_2={tp(I2)}$ A; $I_3=E/Z_3={tp(I3)}$ A.',
          f'(iii) $I_s=E/Z_T={tp(Is)}$ A, and $I_1+I_2+I_3={tr(I1+I2+I3)}={tp(I1+I2+I3)}$ A — equal ✓ (KCL).',
          f'(iv) $F_p=\\cos\\theta_T={g(pf)}$ <b>lagging</b> (the current lags $E$ by ${g(abs(pol(ZT)[1]))}^\\circ$).'),
    ans(f'$Z_T={tp(ZT)}\\ \\Omega$, $Y_T={tp(Y)}$ S; $I_1={tp(I1)}$, $I_2={tp(I2)}$, $I_3={tp(I3)}$ A; $F_p={g(pf)}$ lagging.'),
    note('The handwritten "7" on the capacitor in branch 3 was read as $X_C=7\\ \\Omega$.', 'book', 'Reading the figure')),
    flag='2.4.5: the capacitive reactance in branch 3 is handwritten; read as 7 Ω.')

# ---------------------------------------------------------------- 2.5
vs = P(20, -15); w = 4
ZC = 1 / (1j * w * 0.01); ZL = 1j * w * 5; Zp = par(ZC, ZL); Vo = vs * Zp / (60 + Zp)
Q('2.5.1', sol(
    steps('Use phasors with $v_s=20\\cos(4t-15^\\circ)\\Rightarrow V_s=20\\angle-15^\\circ$ V (peak), $\\omega=4$ rad/s.',
          f'$Z_C=\\dfrac1{{j\\omega C}}=\\dfrac1{{j4(0.01)}}=-j25\\ \\Omega$ and $Z_L=j\\omega L=j4(5)=j20\\ \\Omega$.',
          f'$Z_C\\parallel Z_L=\\dfrac{{(-j25)(j20)}}{{-j25+j20}}=\\dfrac{{500}}{{-j5}}=j100\\ \\Omega$.',
          f'Voltage divider with the 60 Ω: $V_o=V_s\\dfrac{{j100}}{{60+j100}}=20\\angle-15^\\circ\\cdot{tp(Zp/(60+Zp))}={tp(Vo)}$ V.'),
    ans(f'$v_o(t)={g(abs(Vo))}\\cos(4t{pol(Vo)[1]:+.2f}^\\circ)$ V')))

vs = P(20, -40 - 90)  # sin -> cosine reference: sin(x) = cos(x-90)
w = 100; ZL = 1j * 0.2 * w; ZC = 1 / (1j * w * 0.5e-3); Zbr = 30 + ZC
Zin = 10 + par(ZL, Zbr); It = vs / Zin; ix = It * ZL / (ZL + Zbr)
Q('2.5.2', sol(
    steps('Convert to a cosine reference: $20\\sin(100t-40^\\circ)=20\\cos(100t-130^\\circ)\\Rightarrow V_s=20\\angle-130^\\circ$ V, $\\omega=100$ rad/s.',
          '$Z_L=j100(0.2)=j20\\ \\Omega$, $Z_C=\\dfrac1{j100(0.5\\times10^{-3})}=-j20\\ \\Omega$.',
          f'The branch carrying $i_x$ is $30-j20={tp(Zbr)}\\ \\Omega$. In parallel with $j20$: $Z_p={tp(par(ZL,Zbr))}\\ \\Omega$.',
          f'$Z_{{in}}=10+Z_p={tp(Zin)}\\ \\Omega$ and $I_t=V_s/Z_{{in}}={tp(It)}$ A.',
          f'Current divider: $I_x=I_t\\dfrac{{j20}}{{j20+30-j20}}=I_t\\dfrac{{j20}}{{30}}={tp(ix)}$ A.'),
    ans(f'$i_x(t)={g(abs(ix))}\\cos(100t{pol(ix)[1]:+.2f}^\\circ)$ A $={g(abs(ix))}\\sin(100t{pol(ix)[1]+90:+.2f}^\\circ)$ A')))

# ---------------------------------------------------------------- 2.6 power
V = P(120, -20); I = P(4, 10); Zl = V / I; S = abs(V) * abs(I) / 2
Q('2.6.1', sol(
    steps('Phasors (peak): $V=120\\angle-20^\\circ$ V, $I=4\\angle10^\\circ$ A, $\\omega=100\\pi$ rad/s.',
          f'$Z=V/I=30\\angle-30^\\circ={tr(Zl)}\\ \\Omega$.',
          f'Apparent power $S=V_{{rms}}I_{{rms}}=\\dfrac{{120\\cdot4}}{{2}}={g(S)}$ VA.',
          f'$F_p=\\cos(-30^\\circ)={g(math.cos(D(30)))}$, <b>leading</b>: the current leads the voltage by $30^\\circ$, a capacitive load.',
          f'$Z=R-jX_C$ with $R={g(Zl.real)}\\ \\Omega$ and $X_C={g(-Zl.imag)}\\ \\Omega$, so $C=\\dfrac1{{\\omega X_C}}=\\dfrac1{{100\\pi(15)}}={g(1e6/(100*math.pi*15))}\\ \\mu$F.'),
    ans(f'$S={g(S)}$ VA; $F_p=0.866$ leading; $R={g(Zl.real)}\\ \\Omega$ in series with $C={g(1e6/(100*math.pi*15))}\\ \\mu$F.'),
    note('The paper gives the unit of the voltage as "A"; it is volts.', 'book', 'Printed unit')),
    flag='2.6.1: the printed unit of the voltage is "A"; it is volts.')

th = math.degrees(math.acos(0.5)); Im = 2 * 500 / (50 * 0.5)
Q('2.6.2', sol(
    steps('$\\cos\\theta=0.5\\Rightarrow\\theta=60^\\circ$. Lagging means the current lags the voltage by $60^\\circ$.',
          'Average power $P=\\dfrac{V_mI_m}{2}\\cos\\theta\\Rightarrow I_m=\\dfrac{2P}{V_m\\cos\\theta}=\\dfrac{2(500)}{50(0.5)}=40$ A.',
          'The voltage phase is $+10^\\circ$, so the current phase is $10^\\circ-60^\\circ=-50^\\circ$.'),
    ans('$i=40\\sin(\\omega t-50^\\circ)$ A')))

Z = complex(6, 7 - 15)
Ie = 10  # illustrative: E = 100 V
Q('2.6.3', sol(
    p('The source value is not legible in the scan, so the results are given <b>per unit current</b> and then for an illustrative source $E=100$ V (rms).'),
    steps('$Z_T=R+jX_L-jX_C=6+j7-j15=6-j8=10\\angle-53.13^\\circ\\ \\Omega$ (capacitive).',
          '(i) $P_T=I^2R=6I^2$ W. (ii) $S_T=I^2|Z|=10I^2$ VA. (iii) $Q_T=I^2(X_L-X_C)=-8I^2$ var (the minus sign means <b>capacitive</b>), $F_p=P/S=0.6$ <b>leading</b>.',
          f'For $E=100$ V rms: $I=100/10=10$ A, so $P_T={g(6*Ie**2)}$ W, $S_T={g(10*Ie**2)}$ VA, $Q_T={g(8*Ie**2)}$ var (C), $F_p=0.6$ leading.',
          '(iv) Power triangle: $P_T$ horizontal; $Q_T$ drawn <i>downward</i> for a capacitive net; $S_T$ is the hypotenuse, $\\theta=53.13^\\circ$. The three sides are $6:8:10$ times $I^2$.'),
    ans('$P_T=6I^2$ W, $Q_T=8I^2$ var (capacitive), $S_T=10I^2$ VA, $F_p=0.6$ leading. With $E=100$ V: $600$ W, $800$ var, $1000$ VA.'),
    fig('l2_power_triangles', 'A capacitive load has its reactive power drawn downward.')),
    flag='2.6.3: the source value is not legible; results are given per I² and for an illustrative 100 V.')

S = 8000 / 0.8; I = S / 200; Zl = 200 / I; th = math.acos(0.8)
Zc = Zl * complex(math.cos(th), math.sin(th))
Q('2.6.4', sol(
    steps('Apparent power $S=P/F_p=8000/0.8=10\\,000$ VA.',
          f'$I=S/V=10\\,000/200={g(I)}$ A, so $|Z|=V/I=200/{g(I)}={g(Zl)}\\ \\Omega$.',
          f'Lagging, so the angle is $+\\cos^{{-1}}0.8=+36.87^\\circ$: $Z=4\\angle36.87^\\circ={tr(Zc)}\\ \\Omega$.'),
    ans(f'$Z=3.2+j2.4\\ \\Omega$ (a resistance of 3.2 Ω in series with an inductive reactance of 2.4 Ω)')))

Es = P(50, 60); PT = 200 + 200 + 0 + 100; QT = 100 + 100 - 200 - 200; ST = math.hypot(PT, QT); pf = PT / ST
Is_ = ST / 50; ang = 60 + math.degrees(math.atan2(-QT, PT)) * -1  # capacitive net -> current leads
Ang = 60 + math.degrees(math.atan2(-QT, PT))
Q('2.6.5', sol(
    steps(f'Add the real powers and the reactive powers (inductive $+$, capacitive $-$): $P_T=200+200+0+100={PT}$ W; $Q_T=100+100-200-200={QT}$ var.',
          f'$S_T=\\sqrt{{P_T^2+Q_T^2}}=\\sqrt{{500^2+200^2}}={g(ST)}$ VA.',
          f'$F_p=P_T/S_T={g(pf)}$, <b>leading</b> (net reactive power is capacitive).',
          '<b>Power triangle:</b> $P_T=500$ W horizontal; $Q_T=200$ var drawn downward (capacitive); hypotenuse $S_T=538.5$ VA at $\\theta=-21.8^\\circ$.',
          f'$I_s=S_T/E=538.5/50={g(Is_)}$ A (rms). The current leads the voltage by $21.8^\\circ$: $I_s={g(Is_)}\\angle{g(Ang)}^\\circ$ A.'),
    ans(f'$P_T=500$ W, $Q_T=200$ var (C), $S_T={g(ST)}$ VA; $F_p={g(pf)}$ leading; $I_s={g(Is_)}\\angle{g(Ang)}^\\circ$ A.')))

Pb = 720; Ph = 6400; Pm = 5 * 746 / 0.82; Qm = Pm * math.tan(math.acos(0.72))
Zcap = complex(9, -12); Icap = 208 / abs(Zcap); Pcap = Icap ** 2 * 9; Qcap = -Icap ** 2 * 12; Scap = Icap ** 2 * 15
PT = Pb + Ph + Pm + Pcap; QT = Qm + Qcap; ST = math.hypot(PT, QT); pf = PT / ST; Is_ = ST / 208
ang = -math.degrees(math.atan2(QT, PT))
Q('2.6.6', sol(
    steps('<b>Bulbs:</b> $P=12\\times60=720$ W, $Q=0$, $S=720$ VA.',
          '<b>Heating elements:</b> $P=6400$ W, $Q=0$, $S=6400$ VA.',
          f'<b>Motor:</b> output $5\\ \\text{{hp}}\\times746=3730$ W; input $P=3730/0.82={g(Pm)}$ W. With $F_p=0.72$ lagging ($\\theta=43.95^\\circ$): $S={g(Pm/0.72)}$ VA, $Q=P\\tan\\theta={g(Qm)}$ var (inductive).',
          f'<b>Capacitive load:</b> $Z=9-j12=15\\angle-53.13^\\circ$, $I=208/15={g(Icap)}$ A, $P=I^2R={g(Pcap)}$ W, $Q=-I^2X_C={g(Qcap)}$ var (capacitive), $S={g(Scap)}$ VA.',
          f'<b>Totals:</b> $P_T={g(PT)}$ W, $Q_T={g(Qm)}-{g(-Qcap)}={g(QT)}$ var (inductive), $S_T=\\sqrt{{P_T^2+Q_T^2}}={g(ST)}$ VA, $F_p=P_T/S_T={g(pf)}$ lagging. (Power triangle: $P_T$ horizontal, $Q_T$ upward, $S_T$ hypotenuse.)',
          f'<b>Source current:</b> $I=S_T/E={g(Is_)}$ A, lagging the voltage by $\\cos^{{-1}}{g(pf)}={g(abs(ang))}^\\circ$: $I={g(Is_)}\\angle{g(ang)}^\\circ$ A.'),
    ans(f'$P_T={g(PT)}$ W, $Q_T={g(QT)}$ var, $S_T={g(ST)}$ VA, $F_p={g(pf)}$ lagging, $I={g(Is_)}\\angle{g(ang)}^\\circ$ A.')))

E = P(60, 30)
P1, Q1 = 3600 / 20, 0; P2, Q2 = 400, 600; P3, Q3 = 0, 3600 / 10
PT = P1 + P2 + P3; QT = Q1 + Q2 + Q3; ST = math.hypot(PT, QT); pf = PT / ST; Is_ = ST / 60
ang = 30 - math.degrees(math.atan2(QT, PT))
Q('2.6.7', sol(
    p('Taking $E=60\\angle30^\\circ$ V as an rms phasor, $|E|=60$ V. All branches are across the same voltage.'),
    steps(f'(i) The 20 Ω resistor: $P=E^2/R=3600/20={g(P1)}$ W, $Q=0$, $S={g(P1)}$ VA.',
          f'(ii) The 10 Ω element is the <b>inductive reactance</b> $X_L=10\\ \\Omega$ (shown as a coil): $P=0$, $Q=E^2/X_L=3600/10={g(Q3)}$ var (inductive), $S={g(Q3)}$ VA.',
          f'Box load: $P=400$ W, $Q=600$ var (L), $S={g(math.hypot(400,600))}$ VA.',
          f'(iii) $P_T=180+400+0={g(PT)}$ W; $Q_T=0+600+360={g(QT)}$ var (L); $S_T=\\sqrt{{{g(PT)}^2+{g(QT)}^2}}={g(ST)}$ VA; $F_p={g(pf)}$ lagging.',
          f'(iv) $I_s=S_T/E={g(Is_)}$ A. It lags the voltage by $\\cos^{{-1}}{g(pf)}={g(math.degrees(math.acos(pf)))}^\\circ$, so $I_s={g(Is_)}\\angle{g(ang)}^\\circ$ A.'),
    ans(f'$P_T={g(PT)}$ W, $Q_T={g(QT)}$ var, $S_T={g(ST)}$ VA, $F_p={g(pf)}$ lagging, $I_s={g(Is_)}\\angle{g(ang)}^\\circ$ A.'),
    note('The question says "10 Ω resistor", but in the figure the 10 Ω element is drawn as a coil, so it is treated as $X_L=10\\ \\Omega$. If it were a 10 Ω resistor: $P=360$ W, $Q=0$.', 'book', 'Reading the figure')),
    flag='2.6.7: the "10 Ω resistor" is drawn as an inductor in the figure and treated as X_L = 10 Ω (alternative result noted).')

# ---------------------------------------------------------------- 2.7
def pfc(P_, pf1, pf2, V_, f_):
    Q1 = P_ * math.tan(math.acos(pf1)); Q2 = P_ * math.tan(math.acos(pf2)); Qc = Q1 - Q2
    Cc = Qc / (2 * math.pi * f_ * V_ ** 2)
    return Q1, Q2, Qc, Cc

P_ = 400 * 31.7 * 0.7
Q1, Q2, Qc, Cc = pfc(P_, 0.7, 0.9, 400, 50)
Ic_before = 31.7; Ic_after = P_ / (400 * 0.9)
Q('2.7.1', sol(
    steps(f'Real power: $P=VI\\cos\\phi_M=400(31.7)(0.7)={g(P_)}$ W. It does not change when a capacitor is added.',
          f'Before: $\\phi_M=\\cos^{{-1}}0.7=45.57^\\circ$, $Q_1=P\\tan\\phi_M={g(Q1)}$ var. After: $\\phi=\\cos^{{-1}}0.9=25.84^\\circ$, $Q_2=P\\tan\\phi={g(Q2)}$ var.',
          f'The capacitor must supply $Q_C=Q_1-Q_2={g(Qc)}$ var. Since $Q_C=\\omega CV^2$: $C=\\dfrac{{Q_C}}{{2\\pi fV^2}}=\\dfrac{{{g(Qc)}}}{{2\\pi(50)(400)^2}}={g(Cc*1e6)}\\ \\mu$F.',
          f'Phasor diagram (take $V$ as reference): motor current $I_M=31.7\\angle-45.57^\\circ$ A; capacitor current $I_C=V\\omega C={g(400*2*math.pi*50*Cc)}\\angle+90^\\circ$ A; supply current $I=P/(V\\cos\\phi)={g(Ic_after)}\\angle-25.84^\\circ$ A. The real component of the current is the same before and after ($22.19$ A); only the quadrature part shrinks.'),
    ans(f'$C\\approx{g(Cc*1e6)}\\ \\mu$F; supply current falls from $31.7$ A to ${g(Ic_after)}$ A.'),
    fig('qb_pfc_phasors', 'The capacitor current cancels part of the lagging reactive current; the in-phase part is unchanged.')))

Q1, Q2, Qc, Cc = pfc(50e3, 0.6, 0.9, 10e3, 60)
Q('2.7.2', sol(
    steps(f'$P=50$ kW. Before: $\\phi_1=\\cos^{{-1}}0.6=53.13^\\circ$, $Q_1=P\\tan\\phi_1={g(Q1/1e3)}$ kvar.',
          f'After: $\\phi_2=\\cos^{{-1}}0.9=25.84^\\circ$, $Q_2=P\\tan\\phi_2={g(Q2/1e3)}$ kvar.',
          f'$Q_C=Q_1-Q_2={g(Qc/1e3)}$ kvar.',
          f'$C=\\dfrac{{Q_C}}{{\\omega V^2}}=\\dfrac{{{g(Qc)}}}{{2\\pi(60)(10^4)^2}}={g(Cc*1e6)}\\ \\mu$F.'),
    ans(f'$C\\approx{g(Cc*1e6)}\\ \\mu$F')))

Q('2.7.3', sol(
    steps('<b>Power factor</b> is the ratio of real (average) power to apparent power, $F_p=P/S=\\cos\\theta$, where $\\theta$ is the angle between voltage and current. It tells what fraction of the supplied volt-amperes does useful work. It is "lagging" for an inductive load and "leading" for a capacitive one.',
          '<b>Power factor correction</b> means adding a reactive element, usually a <i>capacitor in parallel</i> with an inductive load, that supplies the load\'s reactive power locally. The real power and the load voltage are unchanged, but the reactive current drawn from the source falls, so $F_p$ moves toward 1.',
          'Why it matters: for the same real power a low $F_p$ means a larger line current $I=P/(V F_p)$, hence larger $I^2R$ losses, thicker cables and bigger transformers; utilities charge a penalty for a poor power factor.'),
    ans('$F_p=P/S$; correction = parallel capacitor with $Q_C=P(\\tan\\phi_1-\\tan\\phi_2)$.')))

Pout = 15 * 746; Pin = Pout / 0.95; S1 = Pin / 0.6; Q1 = Pin * math.tan(math.acos(0.6)); Cc = Q1 / (2 * math.pi * 60 * 208 ** 2)
I1 = S1 / 208; I2 = Pin / 208
Q('2.7.4', sol(
    steps(f'(i) Output $=15\\times746={g(Pout)}$ W; input $P=P_{{out}}/\\eta={g(Pout)}/0.95={g(Pin)}$ W. With $F_p=0.6$ lagging: $S={g(S1)}$ VA and $Q=\\sqrt{{S^2-P^2}}={g(Q1)}$ var (inductive), $\\theta=53.13^\\circ$. <i>Power triangle:</i> $P={g(Pin)}$ W horizontal, $Q$ upward, $S$ hypotenuse.',
          f'(ii) For unity $F_p$ the capacitor must cancel all of $Q$: $Q_C={g(Q1)}$ var, $C=\\dfrac{{Q_C}}{{\\omega V^2}}=\\dfrac{{{g(Q1)}}}{{2\\pi(60)(208)^2}}={g(Cc*1e6)}\\ \\mu$F.',
          f'(iii) Before: $I=S/V={g(I1)}$ A. After: $I=P/V={g(I2)}$ A. The supply current drops by ${g(I1-I2)}$ A (${g((I1-I2)/I1*100)}\\%$).'),
    ans(f'$C\\approx{g(Cc*1e6)}\\ \\mu$F; supply current ${g(I1)}$ A → ${g(I2)}$ A.')))
