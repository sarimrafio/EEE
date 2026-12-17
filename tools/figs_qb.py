"""Figures for the question bank (qb_ prefix)."""
import math
from svglib import Fig, Axes, Phasors
from figs_l7 import _bode_panel

E = math.e


def trans_612_613():
    f = Fig(900, 360)
    # 6.1.2
    ax = Axes(f, 60, 60, 340, 220, 0, 2, 0, 1.4)
    ax.frame(grid_x=[0.4, 0.8, 1.2, 1.6, 2], grid_y=[0.6, 1.2], xlabel='t (s)', ylabel='i_o (A)')
    ax.xticks([(0.4, '0.4'), (0.8, '0.8'), (1.2, '1.2'), (1.6, '1.6'), (2, '2')], y_off=18)
    ax.yticks([(0.6, '0.6'), (1.2, '1.2')])
    ax.curve(lambda t: 1.2 * (1 - E ** (-2.5 * t)), 'sv', n=160)
    ax.hline(1.2, 'sy dash')
    ax.dot(0.4, 1.2 * (1 - 1 / E), 'fy', 4.5)
    ax.label(0.4, 1.2 * (1 - 1 / E), 'τ = 0.4 s: 0.759 A', 's b ty', 'start', 12, 22)
    f.text(230, 40, 'Q 6.1.2:  i_o = 1.2 (1 − e^{−2.5t}) A', 'l b')
    # 6.1.3
    v = lambda t: 4 / 3 * (E ** (-2 * t) - E ** (-0.5 * t))
    ax = Axes(f, 500, 60, 340, 220, 0, 10, -0.8, 0.2)
    ax.frame(grid_x=[2, 4, 6, 8, 10], grid_y=[-0.6, -0.4, -0.2], xlabel='t (s)', ylabel='v (V)')
    ax.xticks([(2, '2'), (4, '4'), (6, '6'), (8, '8'), (10, '10')], y_off=-6)
    ax.yticks([(-0.6, '−0.6'), (-0.4, '−0.4'), (-0.2, '−0.2')])
    ax.curve(v, 'si', n=240)
    tm = math.log(4) / 1.5
    ax.dot(tm, v(tm), 'fy', 4.5)
    ax.label(tm, v(tm), f'min {v(tm):.2f} V at {tm:.2f} s', 's b ty', 'start', 12, 4)
    f.text(670, 40, 'Q 6.1.3:  v = ⁴⁄₃ (e^{−2t} − e^{−0.5t}) V', 'l b')
    return f.svg('Step response of Q 6.1.2 and overdamped capacitor voltage of Q 6.1.3')


def cap_charge():
    f = Fig(900, 360)
    tau = 0.2
    ax = Axes(f, 60, 60, 340, 220, 0, 1, 20, 42)
    ax.frame(grid_x=[0.2, 0.4, 0.6, 0.8, 1], grid_y=[25, 30, 35, 40], xlabel='t (s)', ylabel='v_C (V)')
    ax.xticks([(0.2, 'τ'), (0.4, '2τ'), (0.6, '3τ'), (0.8, '4τ'), (1, '5τ')], y_off=-6)
    ax.yticks([(25, '25'), (30, '30'), (35, '35'), (40, '40')])
    ax.curve(lambda t: 40 - 15 * E ** (-t / tau), 'sv', n=200)
    ax.dot(0, 25, 'fy', 4.5); ax.label(0, 25, '25 V at t = 0', 's b ty', 'start', 10, 24)
    ax.dot(0.1, 40 - 15 * E ** (-0.5), 'fy', 4.5)
    ax.label(0.1, 40 - 15 * E ** (-0.5), 't = 0.1 s: 30.9 V', 's b ty', 'start', 10, 22)
    f.text(230, 40, 'v_C = 40 − 15 e^{−5t} V', 'l b')
    ax = Axes(f, 500, 60, 340, 220, 0, 1, 0, 85)
    ax.frame(grid_x=[0.2, 0.4, 0.6, 0.8, 1], grid_y=[25, 50, 75], xlabel='t (s)', ylabel='i_C (mA)')
    ax.xticks([(0.2, 'τ'), (0.4, '2τ'), (0.6, '3τ'), (0.8, '4τ'), (1, '5τ')], y_off=18)
    ax.yticks([(25, '25'), (50, '50'), (75, '75')])
    ax.curve(lambda t: 75 * E ** (-t / tau), 'si', n=200)
    ax.dot(0, 75, 'fy', 4.5); ax.label(0, 75, '75 mA at t = 0⁺', 's b ty', 'start', 10, -8)
    ax.dot(0.1, 75 * E ** (-0.5), 'fy', 4.5)
    ax.label(0.1, 75 * E ** (-0.5), 't = 0.1 s: 45.5 mA', 's b ty', 'start', 10, -8)
    f.text(670, 40, 'i_C = 75 e^{−5t} mA', 'l b')
    return f.svg('Capacitor voltage rising from 25 V to 40 V and the decaying charging current')


def rlc_over():
    f = Fig(900, 360)
    a, w0 = 150.0, math.sqrt(500.0)
    r = math.sqrt(a * a - w0 * w0); s1, s2 = -a + r, -a - r
    A = 50 / (10 * (s1 - s2))
    i = lambda t: 1000 * A * (E ** (s1 * t) - E ** (s2 * t))
    tm = math.log(s2 / s1) / (s1 - s2)
    ax = Axes(f, 60, 60, 340, 220, 0, 0.06, 0, 20)
    ax.frame(grid_x=[0.01, 0.02, 0.03, 0.04, 0.05, 0.06], grid_y=[5, 10, 15], xlabel='t (s)', ylabel='i (mA)')
    ax.xticks([(0.02, '0.02'), (0.04, '0.04'), (0.06, '0.06')], y_off=18)
    ax.yticks([(5, '5'), (10, '10'), (15, '15')])
    ax.curve(i, 'sv', n=240)
    ax.dot(tm, i(tm), 'fy', 4.5)
    ax.label(tm, i(tm), f'max {i(tm):.2f} mA at {tm*1000:.1f} ms', 's b ty', 'start', 10, -10)
    f.text(230, 40, 'First 60 ms: the fast rise', 'l b')
    ax = Axes(f, 500, 60, 340, 220, 0, 4, 0, 20)
    ax.frame(grid_x=[1, 2, 3, 4], grid_y=[5, 10, 15], xlabel='t (s)', ylabel='i (mA)')
    ax.xticks([(1, '1'), (2, '2'), (3, '3'), (4, '4')], y_off=18)
    ax.yticks([(5, '5'), (10, '10'), (15, '15')])
    ax.curve(i, 'si', n=400)
    f.text(670, 40, 'First 4 s: the slow decay', 'l b')
    return f.svg('Overdamped RLC current, enlarged at the start and over four seconds')


def bode_722():
    f = Fig(900, 600)
    _bode_panel(f, 70, 50, 740, 200, 190, [('K', 1), ('p', 1, 1), ('p', 10, 1)], -1, 3, -90, 10,
                -200, 20, [-80, -60, -40, -20, 0], [-180, -135, -90, -45, 0],
                'H(ω) = 10 / ((1 + jω)(10 + jω)) = 1 / ((1 + jω)(1 + jω/10))')
    return f.svg('Bode magnitude and phase plot for 10 divided by (1 + jw)(10 + jw)')


def pfc_phasors():
    f = Fig(900, 420)
    V, IM, pf1, pf2 = 400.0, 31.7, 0.7, 0.9
    P_ = V * IM * pf1
    ph1, ph2 = math.acos(pf1), math.acos(pf2)
    Ir = P_ / V                       # in-phase current, unchanged
    Iq1, Iq2 = Ir * math.tan(ph1), Ir * math.tan(ph2)
    Ic = Iq1 - Iq2
    Is = P_ / (V * pf2)
    Pp = Phasors(f, 150, 110, 11)
    Pp.axes(xr=(-1, 30), yr=(-24, 12))
    Pp.vec(Ir * 1.0, 0, '', 'sm dash', 'fm', 'tm', head=1)
    f.text(Pp.P(Ir, 0)[0] + 10, Pp.P(Ir, 0)[1] - 8, 'V (reference)', 's m', 'start')
    Pp.vec(Ir, -Iq1, 'I_M = 31.7 A', 'sr', 'fr', 'tr', ldx=10, ldy=14)
    Pp.vec(0, Ic, '', 'spu', 'fpu', 'tpu', start=(Ir, -Iq1))
    f.text(Pp.P(Ir, -(Iq1 + Iq2) / 2)[0] + 12, Pp.P(Ir, -(Iq1 + Iq2) / 2)[1] + 4, 'I_C = %.2f A' % Ic, 's b tpu', 'start')
    Pp.vec(Ir, -Iq2, 'I = %.2f A' % Is, 'sg', 'fg', 'tg', ldx=12, ldy=-6)
    Pp.angle(7, 0, -math.degrees(ph1), '', cls='sr')
    Pp.angle(11, 0, -math.degrees(ph2), '', cls='sg')
    f.text(Pp.P(11.0, -8.6)[0], Pp.P(11.0, -8.6)[1], '45.57°', 's tr b', 'start')
    f.text(Pp.P(12.5, -2.2)[0], Pp.P(12.5, -2.2)[1], '25.84°', 's tg b', 'start')
    f.text(520, 90, 'Before and after power-factor correction (Q 2.7.1)', 'l b ty', 'start')
    for k, (t, c) in enumerate([
            ('Motor current  I_M = 31.7 A at 0.7 lagging  (45.57°)', 'tr'),
            ('Capacitor current  I_C = %.2f A, 90° ahead of V' % Ic, 'tpu'),
            ('Supply current  I = %.2f A at 0.9 lagging  (25.84°)' % Is, 'tg'),
            ('In-phase part of the current: %.2f A, the same before and after' % Ir, 'ty'),
            ('Only the reactive part shrinks: %.2f A → %.2f A' % (Iq1, Iq2), 'ty')]):
        f.text(520, 130 + 30 * k, t, 's b ' + c, 'start')
    return f.svg('Phasor diagram of the motor, capacitor and supply currents before and after power factor correction')


FIGS = {
    'qb_pfc_phasors': pfc_phasors,
    'qb_trans_612_613': trans_612_613,
    'qb_cap_charge': cap_charge,
    'qb_rlc_over': rlc_over,
    'qb_bode_722': bode_722,
}
