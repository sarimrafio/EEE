"""Shared helpers for the question-bank solutions: formatting, a complex nodal solver, HTML snippets.
Every number printed on the Question Bank page is produced by code in this package."""
import cmath
import math

import numpy as np

D = math.radians


def P(mag, deg):
    return cmath.rect(mag, D(deg))


def pol(z):
    return abs(z), math.degrees(cmath.phase(z))


def g(x, d=4):
    """Trimmed significant-figure number for text."""
    if isinstance(x, complex):
        raise TypeError
    if abs(x) < 1e-12:
        return '0'
    if 1e4 <= abs(x) < 1e9:
        n = int(round(x, d - 1 - int(math.floor(math.log10(abs(x))))))
        t = f'{abs(n):,}'.replace(',', '\\,')
        return ('-' if n < 0 else '') + t
    s = f'{x:.{d}g}'
    if 'e' in s:
        m, e = s.split('e')
        return f'{m}\\times10^{{{int(e)}}}'
    return s


def tp(z, d=4, unit=''):
    """LaTeX polar form  r\\angle\\theta^\\circ"""
    r, a = pol(z)
    if abs(a) < 1e-9:
        a = 0.0
    return f'{g(r, d)}\\angle {g(a, d)}^\\circ' + (f'\\,\\mathrm{{{unit}}}' if unit else '')


def tr(z, d=4, unit=''):
    """LaTeX rectangular form  a + jb"""
    a, b = z.real, z.imag
    if abs(a) < 1e-9 * max(1, abs(b)):
        a = 0.0
    if abs(b) < 1e-9 * max(1, abs(a)):
        b = 0.0
    sign = '-' if b < 0 else '+'
    out = f'{g(a, d)} {sign} j{g(abs(b), d)}'
    return out + (f'\\,\\mathrm{{{unit}}}' if unit else '')


def u(x, unit, d=4):
    return f'{g(x, d)}\\,\\mathrm{{{unit}}}'


# ---------------------------------------------------------------- nodal analysis (phasor or DC)
def nodal(elems, ref='0'):
    """elems: ('Z',a,b,z) | ('V',a,b,v) -> V(a)-V(b)=v | ('I',a,b,i) -> current i flows a->b through the source.
    Returns (node voltages dict, list of branch currents a->b in the order of elems)."""
    nodes = sorted({n for e in elems for n in e[1:3]} - {ref})
    idx = {n: k for k, n in enumerate(nodes)}
    vs = [k for k, e in enumerate(elems) if e[0] == 'V']
    N = len(nodes) + len(vs)
    A = np.zeros((N, N), dtype=complex)
    b = np.zeros(N, dtype=complex)

    def add(r, c, val):
        if r is not None and c is not None:
            A[r, c] += val

    for k, (t, a, bb, v) in enumerate(elems):
        ia, ib = idx.get(a), idx.get(bb)
        if t == 'Z':
            y = 1 / v
            add(ia, ia, y); add(ib, ib, y); add(ia, ib, -y); add(ib, ia, -y)
        elif t == 'I':
            if ia is not None: b[ia] -= v
            if ib is not None: b[ib] += v
        elif t == 'V':
            j = len(nodes) + vs.index(k)
            if ia is not None: A[ia, j] += 1; A[j, ia] += 1
            if ib is not None: A[ib, j] -= 1; A[j, ib] -= 1
            b[j] = v
    x = np.linalg.solve(A, b)
    V = {n: x[idx[n]] for n in nodes}
    V[ref] = 0j
    cur = []
    for k, (t, a, bb, v) in enumerate(elems):
        if t == 'Z':
            cur.append((V[a] - V[bb]) / v)
        elif t == 'I':
            cur.append(v)
        else:
            cur.append(x[len(nodes) + vs.index(k)])
    return V, cur


def par(*zs):
    return 1 / sum(1 / z for z in zs)


# ---------------------------------------------------------------- HTML snippets
def steps(*items):
    return '<ol class="steps">' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'


def ans(t):
    return f'<div class="answer">{t}</div>'


def note(t, kind='warn', title='Source note'):
    return f'<div class="callout {kind}"><span class="ct">{title}</span>{t}</div>'


def p(t):
    return f'<p>{t}</p>'


def sol(*parts):
    return '<details class="solution"><summary>Solution</summary><div class="dbody">' + ''.join(parts) + '</div></details>'


def fig(name, cap):
    return '{{fig:' + name + '|' + cap + '}}'


def table(head, rows):
    h = ''.join(f'<th>{c}</th>' for c in head)
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<div class="tablewrap"><table class="t"><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'


SOL = {}      # question id -> html of the solution block (+ optional figure markup)
FLAGS = {}    # question id -> short text for the "read with care" list


def Q(qid, html, flag=None):
    SOL[qid] = html
    if flag:
        FLAGS[qid] = flag
