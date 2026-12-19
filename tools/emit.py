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
for n in [*range(1, 9), 'qb', 'qb2', 'x']:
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
        write(os.path.join(OUT, 'qbank.html'), sub_figs(read('content/qbank.html')))
        meta['hasQbank'] = True
        print('emitted qbank')

    write(os.path.join(OUT, 'meta.json'), json.dumps(meta, ensure_ascii=False, indent=1))
    print('done; figures registered:', len(FIGS))


if __name__ == '__main__':
    main()
