#!/usr/bin/env python3
"""
Content emitter for AC Circuits Studio (React + Astryx edition).

    python3 tools/emit.py          (or: npm run content)

Reads    content/lecture-N.html, content/formulas.html   hand-written page bodies
         tools/figs_lN.py                                diagram code (SVG strings)
         tools/meta.py                                   titles, goals, reading lists
Writes   src/generated/lecture-N.html                    bodies with every {{fig:..}} replaced by its SVG
         src/generated/formulas.html                     (only if content/formulas.html exists)
         src/generated/meta.json                         site + lecture metadata, and which lectures exist

The generated files are committed, so `npm run build` needs only Node. Run this
whenever you edit content/ or tools/.

Placeholders inside content/*.html
    {{fig:name|caption}}   a captioned <figure class="fig"> holding the diagram `name`
    {{svg:name}}           the bare <svg>
"""
import importlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from meta import LECTURES, SITE  # noqa: E402

OUT = os.path.join(ROOT, 'src', 'generated')

# ---------------------------------------------------------------- diagram registry
FIGS = {}
for n in [*range(1, 9), 'qb', 'qb2', 'x', 'bk']:
    try:
        mod = importlib.import_module(f'figs_l{n}' if isinstance(n, int) else f'figs_{n}')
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


# ---- question bank: question on the left, solution on the right (wide screens) ----
QFIG = re.compile(r'<figure class="fig">.*?</figure>', re.S)
QTOK = re.compile(r'\s*(?:(?P<qtext><div class="qtext">.*?</div>)|(?P<qn><p class="qn">.*?</p>)|'
                  r'(?P<fig><figure class="fig">.*?</figure>)|(?P<qsrc><p class="qsrc">.*?</p>))', re.S)
QCARD = re.compile(r'(?P<head><div class="example qcard[^>]*>.*?<div class="eb">)\n(?P<body>.*?)'
                   r'(?P<det><details class="solution">.*</details>)\n</div></div>(?P<rest>.*)\Z', re.S)
try:
    with open(os.path.join(ROOT, 'content', 'qlayout.json'), encoding='utf-8') as _f:
        QLAYOUT = json.load(_f)   # per-question layout, written by tools/qlayout.cjs
except FileNotFoundError:
    QLAYOUT = {}
SOL_FIG = re.compile(r'response|plots?\b|pole-zero|design', re.I)


def is_question_fig(fig):
    """a figure that belongs to the question statement (given circuit / waveform), not to the answer"""
    m = re.search(r'aria-label="([^"]*)"', fig)
    label = m.group(1) if m else ''
    return bool(re.search(r'\bquestions?\b', label, re.I)) and not SOL_FIG.search(label)


def layout_qbank(html):
    parts = re.split(r'(?=<div class="example qcard)', html)
    out, done, kept = [parts[0]], 0, 0
    for chunk in parts[1:]:
        m = QCARD.match(chunk)
        left, right, ok = [], [], bool(m)
        if m:
            body, pos = m.group('body'), 0
            while pos < len(body) and body[pos:].strip():
                t = QTOK.match(body, pos)
                if not t:
                    ok = False
                    break
                pos = t.end()
                if t.group('qtext'):
                    left.append(t.group('qtext'))
                elif t.group('qn'):
                    left.append(t.group('qn'))
                elif t.group('fig'):
                    fg = t.group('fig')   # every diagram starts under the question; answer diagrams may move right to balance a card
                    left.append(fg if is_question_fig(fg) else fg.replace('<figure class="fig">', '<figure class="fig" data-sol="1">', 1))
                else:
                    right.append(t.group('qsrc'))
        if not ok or not left:
            out.append(chunk)
            kept += 1
            continue
        qid = re.search(r'id="(q-[^"]*)"', m.group('head')).group(1)
        lay = QLAYOUT.get(qid, {})
        vbs = iter(lay.get('vb', []))   # tight viewBoxes (document order of the plain layout): no empty margin round a diagram
        trim = lambda h: re.sub(r'(<svg viewBox=")([^"]*)(")', lambda x: x.group(1) + (next(vbs, None) or x.group(2)) + x.group(3), h)
        left = [trim(x) for x in left]
        right = [trim(x) for x in right]
        det = trim(m.group('det'))
        if lay.get('mv'):   # answer diagrams beside the solution instead of under the question
            sol = [f for f in left if 'data-sol="1"' in f]
            left = [f for f in left if 'data-sol="1"' not in f]
            right = [x for x in right if not x.startswith('<details')]
            keep_src = [x for x in right if x.startswith('<p class="qsrc"')]
            right = keep_src + sol + [x for x in right if x not in keep_src]
        right.append(det)
        cls = ' '.join(['qgrid'] + lay.get('cls', []))
        card = (f"{m.group('head')}<div class=\"{cls}\"><div class=\"qleft\">{''.join(left)}</div>"
                f"<div class=\"qright\">{''.join(right)}</div></div></div></div>{m.group('rest')}")
        out.append(card)
        done += 1
    print(f'qbank layout: {done} cards split, {kept} left single-column')
    return ''.join(out)


def read(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as f:
        return f.read()


def write(path, txt):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(txt)


def main():
    os.makedirs(OUT, exist_ok=True)
    for old in os.listdir(OUT):          # drop stale output so removed pages disappear
        if old.endswith('.html') or old == 'meta.json':
            os.remove(os.path.join(OUT, old))

    meta = {'site': SITE, 'lectures': [], 'hasFormulas': False, 'hasQbank': False}
    for L in LECTURES:
        src = os.path.join(ROOT, 'content', f"{L['slug']}.html")
        built = os.path.exists(src)
        if built:
            write(os.path.join(OUT, f"{L['slug']}.html"), sub_figs(read(f"content/{L['slug']}.html")))
            print('emitted', L['slug'])
        else:
            print('no content yet for', L['slug'])
        meta['lectures'].append({**L, 'built': built})

    if os.path.exists(os.path.join(ROOT, 'content', 'formulas.html')):
        write(os.path.join(OUT, 'formulas.html'), sub_figs(read('content/formulas.html')))
        meta['hasFormulas'] = True
        print('emitted formulas')

    if os.path.exists(os.path.join(ROOT, 'content', 'qbank.html')):
        write(os.path.join(OUT, 'qbank.html'), layout_qbank(sub_figs(read('content/qbank.html'))))
        meta['hasQbank'] = True
        print('emitted qbank')

    write(os.path.join(OUT, 'meta.json'), json.dumps(meta, ensure_ascii=False, indent=1))
    print('done; figures registered:', len(FIGS))


if __name__ == '__main__':
    main()
