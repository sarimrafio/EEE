"""Revised question bank: qs.json + the verified solutions of tools/qbank (re-keyed) + fixes.py -> content/qbank.html."""
import html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'qbank')); sys.path.insert(0, os.path.join(HERE, '..'))
import ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8  # noqa: F401  (register the old solutions)
from common import SOL as OLD, p, note, table
from meta2 import CATS, PRIO, REPEATS, FAMILIES
import fixes
import figs_qb2

OUT = os.path.join(HERE, '..', '..', 'content', 'qbank.html')
D = json.load(open(os.path.join(HERE, 'qs.json')))
QS = D['qs']
SKIP = {'Reading the figure', 'Missing data', 'Source note', 'Low-resolution figure', 'Read with care', 'Assumption'}
CALL = re.compile(r'<div class="callout (?:warn|book)"><span class="ct">([^<]*)</span>.*?</div>', re.S)
MARK = re.compile(r'^(\(?(?:i{1,3}|iv|v|vi{0,3}|ix|x)\)|\(?[a-f]\)|(?:i{1,3}|iv|v|vi{0,3}|ix|x)\.|[a-f]\.|\d\.|\d\([a-c]\))\s')
SUBRE = re.compile(r'\b([A-Za-zΦφθΔ])_([A-Za-z0-9]+)\b')


def strip(h):
    return CALL.sub(lambda m: '' if m.group(1) in SKIP else m.group(0), h)


def qtext(q):
    blocks = []
    for l in q['text']:
        s = l.strip()
        if not s:
            continue
        if s.startswith('(Final') or s.startswith('Note'):
            blocks.append(['note', s])
        elif MARK.match(s):
            blocks.append(['item', s])
        elif blocks and blocks[-1][0] != 'note':
            blocks[-1][1] += ' ' + s
        else:
            blocks.append(['p', s])
    out = []
    for kind, t in blocks:
        t = html.escape(t, quote=False)
        t = SUBRE.sub(r'\1<sub>\2</sub>', t)
        out.append({'p': f'<p>{t}</p>', 'item': f'<p class="qi">{t}</p>', 'note': f'<p class="qn">{t}</p>'}[kind])
    return ''.join(out)


def sol_for(q):
    qid = q['id']
    if qid in fixes.NEWSOL:
        body = fixes.NEWSOL[qid]
    else:
        parts = []
        for k, oid in enumerate(q['old']):
            h = strip(OLD[oid])
            if len(q['old']) > 1:
                h = h.replace('<div class="dbody">', f'<div class="dbody"><p class="part"><b>{fixes.PARTS[qid][k]}</b></p>', 1) if False else h
            parts.append(h)
        body = parts[0] if len(parts) == 1 else merge(parts, fixes.PARTS[qid])
    extra = fixes.NOTES.get(qid, '')
    if extra:
        body = body.replace('<div class="dbody">', '<div class="dbody">' + extra, 1)
    return body


def merge(parts, names):
    inner = []
    for h, nme in zip(parts, names):
        m = re.search(r'<div class="dbody">(.*)</div></details>$', h, re.S)
        inner.append(f'<h4 class="qpart">{nme}</h4>' + m.group(1))
    return '<details class="solution"><summary>Solution</summary><div class="dbody">' + ''.join(inner) + '</div></details>'


def src_tag(q):
    first = q['srcs'][0].split(' · ')
    return first[0].title().replace('In-Course', 'In-course') + ' · ' + ' · '.join(first[1:])


def chip(s):
    f = s.split(' · ')
    return f[0].title().replace('In-Course', 'In-course') + ' ' + ' · '.join(f[1:])


def build():
    ids = [q['id'] for q in QS]
    cards = {}
    out = []
    n_num = sum(1 for q in QS if '.T' not in q['id'])
    out.append('<section class="sec" id="intro"><h2><span class="n">★</span>How to use this page</h2>')
    out.append(f'<p>This is the <b>revised, category-wise question bank</b> of PHY-2101: <b>128 distinct questions</b> from the 2020–2025 finals and the 2021–2025 in-course exams, sorted into nine categories and ranked by how often and how heavily each category was examined. Every question is solved, and <b>every circuit, phasor diagram and waveform has been redrawn digitally</b> next to its question. Open a solution only after you have tried the question yourself; each category links to the lecture that teaches it.</p>')
    out.append('<div class="callout key"><span class="ct">How priority is set</span><p>Score = 50% × (finals containing the topic ÷ 6) + 20% × (in-course exams ÷ 9) + 30% × (marks asked ÷ the biggest category). Priority 1 is a score of 0.60 or more, Priority 2 is 0.50 to 0.59, Priority 3 is below 0.50. Marks are totals over every appearance, so they show weight, not what you must attempt: finals are answer-any-five-of-eight.</p></div>')
    rows = []
    for c, (t, pr, sc, fin, inc, asked, mk, lec) in CATS.items():
        rows.append([f'<a href="#ch-{int(c)}">{int(c)}. {html.escape(t)}</a>', f'<span class="prio p{pr}">P{pr}</span>', fin, inc, str(asked), mk, f'{sc:.2f}'])
    out.append('<h3>Priority map</h3>' + table(['Category', 'Priority', 'Finals (of 6)', 'In-course (of 9)', 'Asked', 'Marks', 'Score'], rows))
    out.append('<h3>Questions that keep coming back</h3><p>Word-for-word repeats are shown once, with every paper they appeared in.</p>')
    out.append(table(['×', 'Question', 'Papers', 'Go to'], [[a, html.escape(b), html.escape(c), f'<a href="#q-{q.replace(".", "-")}">Q {q}</a>'] for a, b, c, q in REPEATS]))
    out.append('<p>The same idea with different numbers or wording:</p>')
    out.append(table(['Idea', 'Papers', 'Example'], [[html.escape(a), html.escape(b), f'<a href="#q-{q.replace(".", "-")}">Q {q}</a>'] for a, b, q in FAMILIES]))
    out.append('<div class="callout key"><span class="ct">Conventions</span><ul><li>Phasor magnitudes are <b>rms</b> unless the question says peak; angles are in degrees.</li><li>Every number was computed by a program and checked a second way (for example mesh against nodal analysis), so rounding is the only source of small differences from other books.</li><li>The figures are redrawn from the exam papers, not copied; a handwritten value that was unreadable is marked in the figure and in the solution.</li></ul></div>')
    flags = fixes.FLAGS
    if flags:
        out.append('<div class="callout warn" id="care"><span class="ct">Read with care: scans that were cut off or unclear</span><p>In these questions a value or part of the figure was missing or hard to read in the scanned paper. The solution states which reading was used. If you have the original paper, check these first.</p><ul>')
        for i in sorted(flags, key=lambda s: [int(x) if x.isdigit() else 99 for x in s.split('.')]):
            out.append(f'<li><a href="#q-{i.replace(".", "-")}"><b>Q {i}</b></a>: {SUBRE.sub(r"\1<sub>\2</sub>", html.escape(flags[i], quote=False))}</li>')
        out.append('</ul></div>')
    out.append('<p class="qdisc">Unofficial study notes. The solutions are worked out independently and are not the marking scheme of the course. Short theory questions are answered in the last card of each category.</p></section>')

    for c, (t, pr, sc, fin, inc, asked, mk, lec) in CATS.items():
        qs = [q for q in QS if q['cat'] == c]
        subs = []
        for q in qs:
            if q['sub'] not in subs:
                subs.append(q['sub'])
        cn = int(c)
        out.append(f'<section class="sec" id="ch-{cn}"><h2><span class="n">{cn}</span>{html.escape(t)} <span class="prio p{pr}">Priority {pr}</span></h2>')
        links = ' · '.join(f'<a class="qlec" href="/lecture/{l}">Revise: Lecture {l}</a>' for l in lec)
        out.append(f'<p class="qmeta">{links} · {PRIO[pr]} · score {sc:.2f} · asked in {fin} finals and {inc} in-course exams · {len(qs)} cards</p>')
        out.append('<ul class="qtopics">' + ''.join(f'<li><a href="#t-{cn}-{k}">{html.escape(s.title().replace("Rc ", "RC ").replace("Rlc", "RLC").replace("Rl ", "RL ").replace(" Q ", " Q "))}</a> <span>{sum(1 for q in qs if q["sub"] == s)}</span></li>' for k, s in enumerate(subs)) + '</ul>')
        for k, s in enumerate(subs):
            out.append(f'<h3 id="t-{cn}-{k}">{html.escape(s.title().replace("Rc ", "RC ").replace("Rlc", "RLC").replace("Rl ", "RL "))}</h3>')
            for q in [x for x in qs if x['sub'] == s]:
                qid = q['id']
                theory = '.T' in qid
                tag = chip(q['srcs'][0])
                asked_n = len(q['srcs'])
                chips = f'<span>{html.escape(tag)}</span>' + (f'<span class="rep">asked {asked_n}×</span>' if asked_n > 1 else '')
                title = f' {html.escape(q["title"])}' if theory else ''
                fl = ' qflag' if qid in fixes.FLAGS else ''
                out.append(f'<div class="example qcard{fl}" id="q-{qid.replace(".", "-")}"><div class="eh"><b>Q {qid}{title}</b>{chips}</div><div class="eb">')
                out.append(f'<div class="qtext">{qtext(q)}</div>')
                if q.get('note'):
                    nt = q['note'].replace('NOTE', '').strip()
                    out.append(f'<p class="qn">{html.escape(nt, quote=False)}</p>')
                for name, cap in figs_qb2.CAPTIONS.get(qid, []):
                    out.append('{{fig:' + name + '|' + cap + '}}')
                out.append('<p class="qsrc">Asked in: ' + '; '.join(html.escape(chip(s2)) for s2 in q['srcs']) + '</p>')
                out.append(sol_for(q))
                out.append('</div></div>')
        out.append('</section>')
    text = '\n'.join(out) + '\n'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write(text)
    print('wrote', os.path.normpath(OUT), len(text) // 1024, 'KB;', len(QS), 'cards;', len(fixes.FLAGS), 'flags;', sum(len(v) for v in figs_qb2.CAPTIONS.values()), 'figures')


if __name__ == '__main__':
    build()
