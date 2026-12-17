#!/usr/bin/env python3
"""
Static-site builder for AC Circuits Studio.

    python3 tools/build.py

Reads   src/index.html, src/formulas.html, src/lecture-N.html   (page bodies)
        tools/figs_lN.py                                        (diagram code)
Writes  index.html, formulas.html, lecture-1.html ... lecture-8.html  (site root)

You do NOT need to run this to publish the site: the generated .html files are
already in the repository root. It is only needed if you edit src/ or tools/.
"""
import os, re, sys, importlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from meta import LECTURES, SITE  # noqa

# ---------------------------------------------------------------- diagram registry
FIGS = {}
for n in range(1, 9):
    try:
        mod = importlib.import_module(f'figs_l{n}')
    except ModuleNotFoundError:
        continue
    for k, v in mod.FIGS.items():
        if k in FIGS:
            raise SystemExit(f'duplicate figure name: {k}')
        FIGS[k] = v

FIG_RE = re.compile(r'\{\{fig:([\w\-]+)(?:\|(.*?))?\}\}', re.S)
SVG_RE = re.compile(r'\{\{svg:([\w\-]+)\}\}')

def sub_figs(html):
    def one(m):
        name, cap = m.group(1), m.group(2)
        if name not in FIGS:
            raise SystemExit(f'unknown figure: {name}')
        svg = FIGS[name]()
        c = f'<figcaption>{cap.strip()}</figcaption>' if cap else ''
        return f'<figure class="fig">{svg}{c}</figure>'
    html = FIG_RE.sub(one, html)
    def two(m):
        name = m.group(1)
        if name not in FIGS:
            raise SystemExit(f'unknown figure: {name}')
        return FIGS[name]()
    return SVG_RE.sub(two, html)

# ---------------------------------------------------------------- templates
FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='8' fill='%23e8b923'/%3E%3Cpath d='M5 17q5.5-14 11 0t11 0' "
           "fill='none' stroke='%231a1400' stroke-width='3' stroke-linecap='round'/%3E%3C/svg%3E")

def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{FAVICON}">
<script>try{{var t=JSON.parse(localStorage.getItem('acs-theme')||'"dark"');document.documentElement.setAttribute('data-theme',t)}}catch(e){{}}</script>
<link rel="stylesheet" href="assets/vendor/katex/katex.min.css">
<link rel="stylesheet" href="assets/css/style.css">
</head>'''

def built(slug):
    return os.path.exists(os.path.join(ROOT, 'src', f'{slug}.html'))

def topbar(active):
    items = [('index.html', 'Home', 'home')]
    for L in LECTURES:
        items.append((f"{L['slug']}.html", f"L{L['n']}", f"l{L['n']}"))
    items.append(('formulas.html', 'Formula sheet', 'formulas'))
    def item(h, t, k):
        cls = f'{"on" if k == active else ""}{" hide-s" if k.startswith("l") and k != "home" else ""}'
        if h != 'index.html' and not built(h[:-5]) and h != 'formulas.html':
            return f'<span class="soon hide-s" title="{t}: coming soon">{t}</span>'
        if h == 'formulas.html' and not os.path.exists(os.path.join(ROOT, 'src', 'formulas.html')):
            return f'<span class="soon" title="coming soon">{t}</span>'
        return f'<a href="{h}" class="{cls}" title="{t}">{t}</a>'
    links = ''.join(item(h, t, k) for h, t, k in items)
    return f'''<header class="topbar"><div class="topbar-in">
<button class="iconbtn" id="tocbtn" aria-label="Contents">☰</button>
<a class="brand" href="index.html"><span class="logo">∿</span><span>{SITE['title']}<small>{SITE['course']}</small></span></a>
<nav class="topnav">{links}<button class="iconbtn" id="themebtn" aria-label="Toggle theme">☀</button></nav>
</div></header>'''

FOOT = '''<footer class="site">
<p><b>AC Circuits Studio</b> · independent study notes for PHY-2101 · all diagrams and examples are original work made for learning ·
not affiliated with the university, the instructor or any textbook publisher. Always cross-check with your lecture slides and textbook.</p>
</footer>'''

def scripts(lec=None):
    s = '''<script src="assets/vendor/katex/katex.min.js"></script>
<script src="assets/vendor/katex/auto-render.min.js"></script>
<script src="assets/js/widgets-common.js"></script>
'''
    if lec and os.path.exists(os.path.join(ROOT, 'assets', 'js', f'lec{lec}.js')):
        s += f'<script src="assets/js/lec{lec}.js"></script>\n'
    s += '<script src="assets/js/core.js"></script>\n'
    return s

def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()

def write(path, txt):
    with open(os.path.join(ROOT, path), 'w', encoding='utf-8') as f:
        f.write(txt)

# ---------------------------------------------------------------- pages
def lecture_page(L):
    n = L['n']
    body = sub_figs(read(f"src/{L['slug']}.html"))
    goals = ''.join(f'<li>{g}</li>' for g in L['goals'])
    chips = ''.join(f'<span class="chip">{r}</span>' for r in L['reading']) + f'<span class="chip"><b>Time</b> {L["time"]}</span>'
    prev = LECTURES[n - 2] if n > 1 else None
    nxt = LECTURES[n] if n < len(LECTURES) else None
    pn = '<div class="pn">'
    pn += (f'<a href="{prev["slug"]}.html"><small>← Previous</small>Lecture {prev["n"]}: {prev["short"]}</a>' if prev else '<span></span>')
    if nxt and built(nxt['slug']):
        pn += f'<a class="next" href="{nxt["slug"]}.html"><small>Next →</small>Lecture {nxt["n"]}: {nxt["short"]}</a>'
    elif nxt:
        pn += f'<span class="next soonpn"><small>Next</small>Lecture {nxt["n"]}: {nxt["short"]} (coming soon)</span>'
    elif os.path.exists(os.path.join(ROOT, 'src', 'formulas.html')):
        pn += '<a class="next" href="formulas.html"><small>Finish →</small>Formula sheet</a>'
    else:
        pn += '<span></span>'
    pn += '</div>'
    html = head(f"Lecture {n}: {L['title']} · {SITE['title']}", L['lede'])
    html += f'''
<body data-lecture="{n}">
{topbar(f"l{n}")}
<div class="layout">
<aside class="toc" id="toc"></aside>
<main class="content">
<div class="lec-head">
<span class="badge">Lecture {n}</span>
<h1>{L['title']}</h1>
<p class="lede">{L['lede']}</p>
<div class="chips">{chips}</div>
<div class="goals"><h4>After this lecture you can…</h4><ul>{goals}</ul></div>
</div>
<noscript><div class="callout warn"><span class="ct">JavaScript is off</span>The interactive simulations need JavaScript. The text and static diagrams still work.</div></noscript>
{body}
<div class="studied-toggle"><button class="btn primary" id="studied">Mark this lecture as studied</button></div>
{pn}
</main>
</div>
{FOOT}
{scripts(n)}
</body></html>'''
    write(f"{L['slug']}.html", html)

def cards_html():
    out = ['<div class="cards">']
    for L in LECTURES:
        lis = ''.join(f'<li>{t}</li>' for t in L['topics'])
        if not built(L['slug']):
            out.append(f'''<div class="card soon" data-lec="{L['n']}">
<div class="num">{L['n']}</div>
<h3>{L['title']}</h3>
<p>{L['lede']}</p>
<ul>{lis}</ul>
<div class="meta"><span class="chip"><b>Coming soon</b></span></div>
</div>''')
            continue
        out.append(f'''<a class="card" href="{L['slug']}.html" data-lec="{L['n']}">
<span class="done-mark">✓ studied</span>
<div class="num">{L['n']}</div>
<h3>{L['title']}</h3>
<p>{L['lede']}</p>
<ul>{lis}</ul>
<div class="meta"><span class="chip"><b>Time</b> {L['time']}</span></div>
</a>''')
    out.append('</div>')
    return '\n'.join(out)

def plain_page(src, out, title, desc, active, full=False, lec=None):
    fbtn = ('&nbsp; <a class="btn" href="formulas.html" style="border-bottom:0;display:inline-block;padding:.65rem 1.3rem;font-size:1rem">Formula sheet</a>'
            if os.path.exists(os.path.join(ROOT, 'src', 'formulas.html')) else '')
    body = sub_figs(read(src)).replace('{{cards}}', cards_html()).replace('{{formulas_btn}}', fbtn)
    html = head(f"{title} · {SITE['title']}", desc)
    cls = 'layout full' if full else 'layout'
    toc = '' if full else '<aside class="toc" id="toc"></aside>'
    html += f'''
<body>
{topbar(active)}
<div class="{cls}">
{toc}
<main class="content">
{body}
</main>
</div>
{FOOT}
{scripts(lec)}
</body></html>'''
    write(out, html)

def main():
    for L in LECTURES:
        if os.path.exists(os.path.join(ROOT, 'src', f"{L['slug']}.html")):
            lecture_page(L)
            print('built', L['slug'])
        else:
            print('skip (no source)', L['slug'])
    plain_page('src/index.html', 'index.html', 'Understand AC circuits visually',
               'Interactive, visual notes for PHY-2101: AC fundamentals, phasors, network theorems, transformers, resonance, filters and three-phase power.',
               'home', full=True)
    if os.path.exists(os.path.join(ROOT, 'src', 'formulas.html')):
        plain_page('src/formulas.html', 'formulas.html', 'Formula sheet',
                   'Every key formula from PHY-2101 on one page, grouped by lecture.', 'formulas', full=True)
    write('.nojekyll', '')
    print('done; figures registered:', len(FIGS))

if __name__ == '__main__':
    main()
