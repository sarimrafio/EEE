import math
from common import *
from ch3 import close

Q('5.1.1', sol(
    p('The power drawn by a real transformer exceeds the power it delivers. The difference is lost as heat, in four ways:'),
    steps('<b>Copper (winding) loss, $I^2R$.</b> The primary and secondary windings have resistance, so $P_{cu}=I_p^2R_p+I_s^2R_s$. It grows with the <i>square of the load current</i>, so it is small at no load and largest at full load. It is measured by the <i>short-circuit test</i>.',
          '<b>Hysteresis loss.</b> The alternating flux magnetises the core first one way, then the other. Re-aligning the magnetic domains each half-cycle costs energy equal to the area of the $B$–$H$ loop, so the loss grows with frequency and with the peak flux density, $P_h\\propto fB_m^{\\,n}$ (n about 1.6–2). It is reduced by using soft, high-permeability silicon steel with a narrow loop.',
          '<b>Eddy-current loss.</b> The changing flux induces circulating currents in the core material itself, heating it: $P_e\\propto f^2B_m^2t^2$ ($t$ = sheet thickness). It is reduced by building the core from thin <i>laminations</i> that are insulated from each other.',
          '<b>Stray (leakage-flux) and dielectric losses.</b> Leakage flux induces small eddy currents in the tank, clamps and windings, and the insulation has a small dielectric loss.'),
    p('Hysteresis and eddy loss together make the <b>core (iron) loss</b>. Because the core flux is set by the supply voltage, it is nearly the same from no-load to full-load; it is measured by the <i>open-circuit test</i>. The efficiency is $\\eta=\\dfrac{P_{out}}{P_{out}+P_{cu}+P_{core}}$, and it is greatest when $P_{cu}=P_{core}$.'),
    fig('l5_core_losses', 'Hysteresis (loop area) and eddy currents (induced circulating currents) make the core loss.')))

# 5.2.1
a = 4
Rp, Xp, Rs, Xs, RL = 4, 8, 1, 2, 20
Re = Rp + a ** 2 * Rs; Xe = Xp + a ** 2 * Xs; RLr = a ** 2 * RL
Zt = complex(Re + RLr, Xe)
def run(Vg):
    Ip = Vg / Zt
    Is = a * Ip
    VL = Is * RL
    return Ip, Is, VL
I50 = run(50); I120 = run(120)
# independent check: solve the real two-winding circuit with ideal transformer by solving the secondary directly
Zs_tot = complex(Rs + RL, Xs)
Zin = complex(Rp, Xp) + a ** 2 * Zs_tot
close(Zin, Zt)
Q('5.2.1', sol(
    note('The turns ratio label is cut off at the top edge of the figure; what is visible reads "4 : 1", taken as $N_p:N_s=4:1$, so $a=N_p/N_s=4$ (step-down). The question text prints $V_g=50$ V while the figure shows 120 V; both are worked, and the 50 V answer matches the question text.', 'warn', 'Read with care'),
    p('For an ideal transformer, an impedance on the secondary appears on the primary multiplied by $a^2=16$ (and its current is divided by $a$, its voltage multiplied by $a$). Reflect everything on the secondary side into the primary.'),
    steps(f'<b>(i) Equivalent resistance:</b> $R_e=R_p+a^2R_s=4+16(1)={g(Re)}\\ \\Omega$.',
          f'<b>(ii) Equivalent reactance:</b> $X_e=X_p+a^2X_s=8+16(2)={g(Xe)}\\ \\Omega$.',
          f'<b>(iii) Equivalent circuit (referred to the primary):</b> $V_g$ in series with $R_e={g(Re)}\\ \\Omega$, $jX_e=j{g(Xe)}\\ \\Omega$ and the reflected load $a^2R_L=16(20)={g(RLr)}\\ \\Omega$; the transformer itself has disappeared.',
          f'<b>(iv) Primary current:</b> $Z_T=R_e+a^2R_L+jX_e={g(Re+RLr)}+j{g(Xe)}={tp(Zt)}\\ \\Omega$. For $V_g=50\\angle0^\\circ$ V: $I_p=\\dfrac{{50}}{{{tp(Zt)}}}={tp(I50[0])}$ A. (For the figure\'s 120 V: $I_p={tp(I120[0])}$ A.)',
          f'<b>(v) Load voltage:</b> the secondary current is $I_s=aI_p=4I_p={tp(I50[1])}$ A, so $V_L=I_sR_L={tp(I50[2])}$ V. (For 120 V: $V_L={tp(I120[2])}$ V.)'),
    table(['', '$V_g=50$ V (question text)', '$V_g=120$ V (figure)'],
          [['$I_p$', f'${tp(I50[0])}$ A', f'${tp(I120[0])}$ A'], ['$I_s=4I_p$', f'${tp(I50[1])}$ A', f'${tp(I120[1])}$ A'], ['$V_L$', f'${tp(I50[2])}$ V', f'${tp(I120[2])}$ V']]),
    ans(f'$R_e=20\\ \\Omega$, $X_e=40\\ \\Omega$; for $V_g=50$ V: $I_p={tp(I50[0])}$ A, $V_L={tp(I50[2])}$ V'),
    fig('l5_equiv_ref', 'Everything referred to the primary side.')),
    flag='5.2.1: the question text says Vg = 50 V but the figure shows 120 V (both worked); the turns-ratio label is cut off and read as 4:1.')

# 5.3.1
Np, Ep, f, Es = 50, 200, 60, 2400
Phi = Ep / (4.44 * f * Np); Ns = Np * Es / Ep
Q('5.3.1', sol(
    steps('The primary emf of a transformer is $E_p=4.44fN_p\\Phi_m$ (rms volts, peak flux in webers).',
          f'<b>(i)</b> $\\Phi_m=\\dfrac{{E_p}}{{4.44fN_p}}=\\dfrac{{200}}{{4.44(60)(50)}}={g(Phi*1000)}\\ \\text{{mWb}}$.',
          f'<b>(ii)</b> The coupling is perfect ($k=1$), so the same flux links both windings and the voltage per turn is equal: $\\dfrac{{E_p}}{{E_s}}=\\dfrac{{N_p}}{{N_s}}\\Rightarrow N_s=N_p\\dfrac{{E_s}}{{E_p}}=50\\cdot\\dfrac{{2400}}{{200}}={g(Ns)}$ turns. (Check: ${g(Es/Ns)}$ V per turn on both sides.)'),
    ans(f'$\\Phi_m={g(Phi*1000)}$ mWb; $N_s={g(Ns)}$'),
    fig('l5_ideal', 'Same flux, so the emf is proportional to the number of turns.')))

# 5.3.2
Lp, Np, Ns, k = 0.050, 20, 80, 0.8
M = 0.080
Ls = (M / k) ** 2 / Lp
ep = Np * 0.08; es = Ns * k * 0.08
ep2 = Lp * 0.3e3; es2 = M * 0.3e3
close(M, k * math.sqrt(Lp * Ls))
Q('5.3.2', sol(
    steps(f'<b>(i)</b> The mutual inductance is $M=k\\sqrt{{L_pL_s}}$, so $L_s=\\dfrac{{M^2}}{{k^2L_p}}=\\dfrac{{(80\\text{{ mH}})^2}}{{(0.8)^2(50\\text{{ mH}})}}={g(Ls*1000)}$ mH.',
          f'<b>(ii)</b> Flux rate given: $\\dfrac{{d\\Phi_p}}{{dt}}=0.08$ Wb/s. The whole primary flux links the primary: $e_p=N_p\\dfrac{{d\\Phi_p}}{{dt}}=20(0.08)={g(ep)}$ V. Only the fraction $k=0.8$ of it links the secondary: $e_s=N_s\\,k\\dfrac{{d\\Phi_p}}{{dt}}=80(0.8)(0.08)={g(es)}$ V.',
          f'<b>(iii)</b> Current rate given: $\\dfrac{{di_p}}{{dt}}=0.3$ A/ms $=300$ A/s. $e_p=L_p\\dfrac{{di_p}}{{dt}}=(50\\text{{ mH}})(300)={g(ep2)}$ V and $e_s=M\\dfrac{{di_p}}{{dt}}=(80\\text{{ mH}})(300)={g(es2)}$ V.'),
    ans(f'$L_s={g(Ls*1000)}$ mH; (ii) $e_p={g(ep)}$ V, $e_s={g(es)}$ V; (iii) $e_p={g(ep2)}$ V, $e_s={g(es2)}$ V'),
    fig('l5_mutual', 'Mutual inductance $M=k\\sqrt{L_pL_s}$.')))
