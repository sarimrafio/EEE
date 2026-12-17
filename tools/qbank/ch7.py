import math
import numpy as np
from common import *
from ch3 import close, cf

PI = math.pi

# 7.1.1
fc = 1000.0
C_ = 0.1e-6; R_ = 1 / (2 * PI * fc * C_)
Q('7.1.1', sol(
    p('A passive first-order low-pass filter is a series resistor with a shunt capacitor, the output taken across the capacitor. Its cut-off (−3 dB) frequency is $f_c=\\dfrac{1}{2\\pi RC}$.'),
    steps(f'Choose a convenient capacitor, $C=0.1\\ \\mu$F, and solve for $R$: $R=\\dfrac{{1}}{{2\\pi f_cC}}=\\dfrac{{1}}{{2\\pi(1000)(0.1\\times10^{{-6}})}}={g(R_)}\\ \\Omega$. Use the nearest standard value, $R=1.6\\ \\text{{k}}\\Omega$: $f_c=\\dfrac{{1}}{{2\\pi(1600)(0.1\\ \\mu\\text{{F}})}}={g(1/(2*PI*1600*C_))}$ Hz (within 1 %).',
          'Transfer function: $H(j\\omega)=\\dfrac{V_o}{V_i}=\\dfrac{1}{1+j\\omega RC}=\\dfrac1{1+jf/f_c}$. $|H|=\\dfrac{1}{\\sqrt{1+(f/f_c)^2}}$ and $\\theta=-\\tan^{-1}(f/f_c)$. At $f=f_c$: $|H|=0.707$ (−3 dB) and $\\theta=-45^\\circ$.',
          'Behaviour: signals well below 1 kHz pass with $|H|\\approx1$; above 1 kHz the gain falls at 20 dB per decade (−20 dB at 10 kHz).',
          'Practical rule: the load connected to the output should be much larger than $R$ (at least 10×), or the load will lower the gain and shift $f_c$.'),
    ans(f'$R\\approx1.6\\ \\text{{k}}\\Omega$ in series, $C=0.1\\ \\mu$F to ground, output across $C$: $f_c\\approx1$ kHz'),
    fig('l7_rc_circuits', 'RC low-pass (output across C) and high-pass (output across R) circuits.')))

# 7.1.2
R, C = 20e3, 1200e-12
fc = 1 / (2 * PI * R * C)
u = 0.5
Hh = (1j * u) / (1 + 1j * u)
Q('7.1.2', sol(
    steps(f'$f_c=\\dfrac{{1}}{{2\\pi RC}}=\\dfrac{{1}}{{2\\pi(20\\times10^3)(1200\\times10^{{-12}})}}={g(fc)}$ Hz. The same two parts make either filter: output across $C$ gives the low-pass, output across $R$ gives the high-pass.',
          '<b>(i) Normalized magnitude plots</b> (|H| against $f/f_c$ on a log axis): low-pass $|H|=1/\\sqrt{1+(f/f_c)^2}$, starting at 1 and falling to 0.707 at $f_c$; high-pass $|H|=(f/f_c)/\\sqrt{1+(f/f_c)^2}$, starting near 0 and rising to 0.707 at $f_c$. The two curves cross at $f_c$ and are mirror images.',
          '<b>(ii) Phase plots:</b> low-pass $\\theta=-\\tan^{-1}(f/f_c)$ goes from $0^\\circ$ through $-45^\\circ$ at $f_c$ to $-90^\\circ$; high-pass $\\theta=90^\\circ-\\tan^{-1}(f/f_c)$ goes from $+90^\\circ$ through $+45^\\circ$ at $f_c$ to $0^\\circ$.',
          f'<b>(iii) High-pass at $f=f_c/2$:</b> $A_v=\\dfrac{{j(f/f_c)}}{{1+j(f/f_c)}}=\\dfrac{{j0.5}}{{1+j0.5}}=\\dfrac{{0.5\\angle90^\\circ}}{{1.118\\angle26.57^\\circ}}={tp(Hh)}$.',
          f'So $|A_v|={g(abs(Hh))}$ and the output <b>leads</b> the input by ${g(pol(Hh)[1])}^\\circ$ (at $f=f_c/2={g(fc/2)}$ Hz).'),
    ans(f'$f_c={g(fc)}$ Hz; at $f_c/2$: $|A_v|={g(abs(Hh))}$, $\\theta=+{g(pol(Hh)[1])}^\\circ$'),
    fig('l7_rc_resp', 'Normalized magnitude and phase of both filters, with the −3 dB point at $f_c$.'),
    note('The frequency in part (iii) is not legible in the 2024 scan; the 2023 and 2021 papers give $f=f_c/2$, which is used here.', 'book', 'Source note')),
    flag='7.1.2: in the 2024 paper the frequency in part (iii) is not legible; f = fc/2 from the 2023 and 2021 papers.')

# 7.1.3
R1, C1, R2, C2 = 1e3, 1500e-12, 40e3, 4e-12
f1 = 1 / (2 * PI * R1 * C1); f2 = 1 / (2 * PI * R2 * C2)
def H(f):
    s = 1j * 2 * PI * f
    zc1, zc2 = 1 / (s * C1), 1 / (s * C2)
    zload = R2 + zc2
    z2 = par(R1, zload)
    vi_to_node = z2 / (zc1 + z2)
    return vi_to_node * zc2 / zload
fs = np.logspace(3, 8, 20001)
Hm = np.array([abs(H(x)) for x in fs])
Hmax = Hm.max(); fpk = fs[Hm.argmax()]
Hf1 = H(f1)
Q('7.1.3', sol(
    p('The circuit is a high-pass section ($C_1=1500$ pF, $R_1=1$ kΩ) followed by a low-pass section ($R_2=40$ kΩ, $C_2=4$ pF). Together they make a band-pass filter.'),
    steps(f'<b>(i) Critical frequencies.</b> High-pass: $f_1=\\dfrac{{1}}{{2\\pi R_1C_1}}=\\dfrac{{1}}{{2\\pi(1\\text{{ k}})(1500\\text{{ pF}})}}={g(f1/1000)}$ kHz. Low-pass: $f_2=\\dfrac{{1}}{{2\\pi R_2C_2}}=\\dfrac{{1}}{{2\\pi(40\\text{{ k}})(4\\text{{ pF}})}}={g(f2/1000)}$ kHz.',
          '<b>(ii) Sketch from the critical frequencies:</b> $|H|$ rises at +20 dB/decade up to $f_1=106.1$ kHz, is nearly flat between $f_1$ and $f_2$ (the pass-band, with the lower edge at $f_1$ and upper edge at $f_2=994.7$ kHz) and falls at −20 dB/decade above $f_2$. The pass-band is about a decade wide, so the two sections hardly interact.',
          f'<b>(iii) Actual $V_o$ at $f_1$.</b> Because $f_1$ is the high-pass critical frequency, the high-pass section alone would give $0.707$. Loading by the second section ($R_2+C_2$ in parallel with $R_1$) changes this slightly: the exact (loaded) transfer function evaluated at $f_1$ gives $|V_o/V_i|={g(abs(Hf1))}$.',
          f'The largest gain of the loaded circuit is ${g(Hmax)}$ (at about ${g(fpk/1000)}$ kHz), so the level that defines the band edges is $0.707\\times{g(Hmax)}={g(0.7071*Hmax)}$. Comparing: $|V_o/V_i|$ at $f_1$ is <b>{g(abs(Hf1))}</b>, ' + ('slightly <b>below</b>' if abs(Hf1) < 0.7071 * Hmax else 'slightly <b>above</b>') + f' that level, so the true lower cut-off lies a little ' + ('above' if abs(Hf1) < 0.7071 * Hmax else 'below') + ' 106.1 kHz: the simple $1/(2\\pi RC)$ estimates are only first approximations when the two sections are cascaded.'),
    ans(f'$f_1={g(f1/1000)}$ kHz, $f_2={g(f2/1000)}$ kHz; $|V_o/V_i|$ at $f_1$ = {g(abs(Hf1))} versus the band-edge level {g(0.7071*Hmax)}'),
    fig('l7_bp_cascade', 'The cascade and its exact loaded response.')))

# 7.1.4
Q('7.1.4', sol(
    table(['', 'Band-pass filter', 'Band-stop (notch) filter'],
          [['Passes', 'a band of frequencies between $f_1$ and $f_2$', 'all frequencies <i>except</i> a band between $f_1$ and $f_2$'],
           ['Rejects', 'frequencies below $f_1$ and above $f_2$', 'frequencies inside the band $f_1$ to $f_2$'],
           ['Gain at $f_0$', 'maximum (0 dB for the series RLC)', 'minimum (ideally zero)'],
           ['Series RLC', 'output across $R$', 'output across the $L$–$C$ pair'],
           ['Examples', 'radio tuning, channel selection', '50/60 Hz mains-hum rejection, interference removal']]),
    p('Both are described by the centre frequency $f_0=\\dfrac{1}{2\\pi\\sqrt{LC}}$, the bandwidth $BW=f_2-f_1$ and the quality factor $Q=f_0/BW$ (a higher $Q$ means a narrower band). Half-power (−3 dB) frequencies $f_1,f_2$ bound the band in both cases.'),
    fig('l7_filter_types', 'Low-pass, high-pass, band-pass and band-stop responses.')))

# 7.1.5
R, L, C = 250.0, 1e-3, 40e-12
f0 = 1 / (2 * PI * math.sqrt(L * C)); BW = R / (2 * PI * L); Qf = f0 / BW
fa = -R / (4 * PI * L) + math.sqrt((R / (4 * PI * L)) ** 2 + f0 ** 2)
fb = R / (4 * PI * L) + math.sqrt((R / (4 * PI * L)) ** 2 + f0 ** 2)
Q('7.1.5', sol(
    steps(f'<b>(a)</b> $f_0=\\dfrac1{{2\\pi\\sqrt{{LC}}}}=\\dfrac1{{2\\pi\\sqrt{{(10^{{-3}})(40\\times10^{{-12}})}}}}={g(f0/1000)}$ kHz.',
          f'<b>(b)</b> Bandwidth $BW=\\dfrac{{R}}{{2\\pi L}}=\\dfrac{{250}}{{2\\pi(10^{{-3}})}}={g(BW/1000)}$ kHz. The half-power frequencies are $f_{{1,2}}=\\mp\\dfrac{{R}}{{4\\pi L}}+\\sqrt{{\\left(\\dfrac{{R}}{{4\\pi L}}\\right)^2+f_0^2}}$, giving $f_1={g(fa/1000)}$ kHz and $f_2={g(fb/1000)}$ kHz. (Since $Q$ is high, $f_{{1,2}}\\approx f_0\\mp BW/2=${g((f0-BW/2)/1000)}$, ${g((f0+BW/2)/1000)}$ kHz.)',
          f'<b>(c)</b> $Q=\\dfrac{{f_0}}{{BW}}=\\dfrac{{{g(f0/1000)}}}{{{g(BW/1000)}}}={g(Qf)}$ (also $Q=\\omega_0L/R=\\dfrac{{2\\pi(795.8\\text{{ k}})(1\\text{{ mH}})}}{{250}}={g(2*PI*f0*L/R)}$).'),
    ans(f'$f_0={g(f0/1000)}$ kHz; $f_1={g(fa/1000)}$ kHz, $f_2={g(fb/1000)}$ kHz (BW ${g(BW/1000)}$ kHz); $Q={g(Qf)}$'),
    fig('l7_rlc_filters', 'The series RLC band-stop filter and its notch.')))

# 7.2.1
close(math.degrees(math.atan2(0,1)+math.pi/2-math.atan(2/2)-math.atan(2/10)),33.69,tol=1e-2)
close(math.degrees(math.pi/2-math.atan(10/2)-math.atan(1)),-33.69,tol=1e-2)
h1 = lambda w: 20*math.log10(abs(200j*w/((2+1j*w)*(10+1j*w))))
close(h1(1e-3*0+100), 20*math.log10(200*100/ (abs(2+100j)*abs(10+100j))), tol=1e-9)
Q('7.2.1', sol(
    steps('Put the gain in standard form by taking out the constants of each factor: $(2+j\\omega)=2\\left(1+\\dfrac{j\\omega}{2}\\right)$ and $(10+j\\omega)=10\\left(1+\\dfrac{j\\omega}{10}\\right)$.',
          '$$H(\\omega)=\\frac{200\\,j\\omega}{2\\cdot10\\left(1+\\frac{j\\omega}{2}\\right)\\left(1+\\frac{j\\omega}{10}\\right)}=\\frac{10\\,j\\omega}{\\left(1+\\frac{j\\omega}{2}\\right)\\left(1+\\frac{j\\omega}{10}\\right)}$$',
          'Four building blocks: a constant $K=10$ (20 dB), a zero at the origin $j\\omega$, a pole at $\\omega=2$ and a pole at $\\omega=10$ rad/s.',
          '<b>Magnitude (straight lines).</b> The term $10j\\omega$ alone is $+20$ dB/decade and passes through $20\\log(10\\cdot1)=20$ dB at $\\omega=1$. At $\\omega=2$ the first pole turns the slope to 0 dB/decade, so the magnitude is $20\\log(10\\cdot2)=26$ dB from $\\omega=2$ to $\\omega=10$. At $\\omega=10$ the second pole turns the slope to $-20$ dB/decade.',
          '<b>Phase.</b> $\\theta=90^\\circ-\\tan^{-1}(\\omega/2)-\\tan^{-1}(\\omega/10)$: $+90^\\circ$ at low frequency, $+33.7^\\circ$ at $\\omega=2$, exactly $0^\\circ$ at $\\omega=\\sqrt{20}\\approx4.47$ (where the two arctangents add to $90^\\circ$), $-33.7^\\circ$ at $\\omega=10$ and $-90^\\circ$ at high frequency. The straight-line sketch steps down through $0^\\circ$ over the range $\\omega=0.2$ to $100$.',
          f'Check with exact values: at $\\omega=2$ the true magnitude is $20\\log\\left(\\dfrac{{20}}{{\\sqrt2\\sqrt{{1.04}}}}\\right)={g(h1(2))}$ dB, about 3 dB below the 26 dB line, as expected at a corner (the exact curve is plotted in the figure).'),
    ans('Band-pass shape: $+20$ dB/dec up to 2 rad/s, flat at 26 dB to 10 rad/s, then $-20$ dB/dec; phase $+90^\\circ\\to-90^\\circ$ through $0^\\circ$'),
    fig('l7_bode_ex143', 'Bode plot of $H(\\omega)=200j\\omega/[(2+j\\omega)(10+j\\omega)]$: dashed terms, gold asymptotes, exact curves.')))

# 7.2.2
h2 = lambda w: 20*math.log10(abs(10/((1+1j*w)*(10+1j*w))))
ph2 = math.degrees(-math.atan(math.sqrt(10))-math.atan(math.sqrt(10)/10)); close(ph2,-90.0,tol=1e-6)
Q('7.2.2', sol(
    steps('Standard form: $(10+j\\omega)=10\\left(1+\\dfrac{j\\omega}{10}\\right)$, so $H(\\omega)=\\dfrac{10}{10(1+j\\omega)(1+j\\omega/10)}=\\dfrac{1}{(1+j\\omega)\\left(1+\\frac{j\\omega}{10}\\right)}$.',
          'The constant is $K=1$ (0 dB); the two poles are at $\\omega=1$ and $\\omega=10$ rad/s. There are no zeros.',
          '<b>Magnitude.</b> 0 dB (flat) up to $\\omega=1$; then $-20$ dB/decade from 1 to 10, reaching $-20$ dB at $\\omega=10$; then $-40$ dB/decade above 10 ($-60$ dB at $\\omega=100$).',
          '<b>Phase.</b> $0^\\circ$ at low frequency; $-45^\\circ$ at $\\omega=1$ (plus a small extra from the second pole); $-90^\\circ$ at $\\omega=\\sqrt{10}\\approx3.16$; $-135^\\circ$ at $\\omega=10$; $-180^\\circ$ at high frequency. A low-pass response with two poles.',
          f'Exact values at the corners: $\\omega=1$: ${g(h2(1))}$ dB (3 dB below the line, plus a little from the second pole); $\\omega=10$: ${g(h2(10))}$ dB (the line says $-20$ dB).'),
    ans('Low-pass: 0 dB to 1 rad/s, $-20$ dB/dec to 10 rad/s, $-40$ dB/dec beyond; phase $0^\\circ\\to-180^\\circ$'),
    fig('qb_bode_722', 'Bode plot of $H(\\omega)=10/[(1+j\\omega)(10+j\\omega)]$.')))

# 7.2.3
Q('7.2.3', sol(
    note('The top wire of the figure is cut off; the current source, the $4\\ \\Omega+2$ H branch and the 0.5 F capacitor are taken to be connected in parallel (the source current splits between the other two).', 'book', 'Reading the figure'),
    steps('In the $s$-domain the impedance of the $R$–$L$ branch is $Z_1=4+2s$, and that of the capacitor is $Z_2=\\dfrac1{0.5s}=\\dfrac2s$.',
          'Current divider (the output $I_o$ is the capacitor current): $I_o=I_s\\dfrac{Z_1}{Z_1+Z_2}$.',
          '$$\\frac{I_o}{I_s}=\\frac{4+2s}{4+2s+\\dfrac2s}=\\frac{s(4+2s)}{s(4+2s)+2}=\\frac{2s^2+4s}{2s^2+4s+2}=\\frac{s(s+2)}{(s+1)^2}.$$',
          'Frequency response: $H(\\omega)=\\dfrac{j\\omega(j\\omega+2)}{(j\\omega+1)^2}$.',
          '<b>Zeros</b> (numerator $=0$): $s=0$ and $s=-2$. <b>Poles</b> (denominator $=0$): $s=-1$, a <i>double</i> pole.',
          'Behaviour: the zero at the origin makes $H(0)=0$ (a capacitor blocks dc), and $H\\to1$ as $\\omega\\to\\infty$ (the capacitor acts as a short and takes all of the source current): a high-pass response.'),
    ans('$\\dfrac{I_o}{I_s}=\\dfrac{s(s+2)}{(s+1)^2}$; zeros at $0$ and $-2$; double pole at $-1$')))
