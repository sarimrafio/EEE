"""Merge questions.json with the solutions of ch1..ch8 into content/qbank.html."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import ch1, ch2, ch3, ch4, ch5, ch6, ch7, ch8  # noqa: F401  (importing registers the solutions)
from common import SOL, FLAGS

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'content', 'qbank.html')

d = json.load(open(os.path.join(HERE, 'questions.json')))
d['topic'].pop('0.7', None)          # parser artefact (a wrapped line of Q 2.7.1)
LEC = {c: int(c) for c in d['chap']}  # chapter N revises lecture N

# text fixes for characters lost when the PDF text was extracted (subscripts, a wrapped line)
FIX = {
    '1.4.5': [('is = 20', 'i_s = 20'), ('i2 = 6', 'i₂ = 6'), ('current i1 (using', 'current i₁ (using')],
    '2.1.1': [('E, VR, VL, and VC,', 'E, V_R, V_L, and V_C,'), ('impedance Z in', 'impedance Z_T in'), ('voltages V , V , and V in', 'voltages V_R, V_L, and V_C in')],
    '2.1.5': [('phasor sum of V , V and V ,', 'phasor sum of V_R, V_L and V_C,'), ('Find V and V using', 'Find V_R and V_C using')],
    '2.6.5': [('Find P , Q , and S .', 'Find P_T, Q_T, and S_T.'), ('power factor F .', 'power factor F_p.')],
    '2.7.1': [('ΦM =\nlagging.', 'Φ_M = 0.7 lagging. Calculate the capacitance required in parallel with the motor to raise the power factor to Φ = 0.9.'),
              ('IM = 31.7', 'I_M = 31.7')],
    '8.2.1': [('angles θ and θ for', 'angles θ₂ and θ₃ for')],
    '8.3.1': [('angles θ and θ .', 'angles θ₂ and θ₃.')],
}
DROP = {'2.1.1': ['T'], '2.1.5': ['R  L       C', 'R        C'], '2.6.5': ['T  T       T', 'p'],
        '2.1.1b': ['R   L       C'], '8.2.1': ['2      3'], '8.3.1': ['2       3']}

MARK = re.compile(r'^(\(?(?:i{1,3}|iv|v|vi{0,3}|ix|x)\)|\(?[a-f]\)|(?:i{1,3}|iv|v|vi{0,3}|ix|x)\.|[a-f]\.|\d\.)\s')


def question_html(q):
    lines = q['raw']
    qid = q['id']
    drop = set(DROP.get(qid, [])) | set(DROP.get(qid + 'b', []))
    lines = [l for l in lines if l.strip() not in drop]
    text = '\n'.join(lines)
    for a, b in FIX.get(qid, []):
        if a not in text:
            raise SystemExit(f'fix for {qid} did not match: {a!r}')
        text = text.replace(a, b)
    blocks = []   # (kind, text)
    for l in text.split('\n'):
        s = l.strip()
        if not s:
            continue
        indented = l.startswith(' ')
        if s.startswith('Note:'):
            blocks.append(['note', s])
        elif indented and MARK.match(s):
            blocks.append(['item', s])
        elif blocks and (not indented or blocks[-1][0] in ('item', 'note')):
            blocks[-1][1] += ' ' + s
        else:
            blocks.append(['p', s])
    out = []
    for kind, t in blocks:
        t = html.escape(t, quote=False)
        t = re.sub(r'\b([A-Za-zΦφθΔ])_([A-Za-z0-9]+)\b', r'\1<sub>\2</sub>', t)
        out.append({'p': f'<p>{t}</p>', 'item': f'<p class="qi">{t}</p>', 'note': f'<p class="qn">{t}</p>'}[kind])
    return ''.join(out)


def src_html(src):
    parts = [s.strip() for s in src.split('|')]
    return parts


def build():
    byt = {}
    for q in d['qs']:
        t = '.'.join(q['id'].split('.')[:2])
        byt.setdefault(t, []).append(q)
    missing = [q['id'] for q in d['qs'] if q['id'] not in SOL]
    if missing:
        raise SystemExit(f'no solution for: {missing}')
    extra = set(SOL) - {q['id'] for q in d['qs']}
    if extra:
        raise SystemExit(f'solutions without a question: {sorted(extra)}')
    qs = {q['id']: q for q in d['qs']}

    out = []
    out.append('<section class="sec" id="intro"><h2><span class="n">★</span>How to use this page</h2>')
    out.append(f'<p>This is the complete <b>chapter-wise question bank</b> of PHY-2101: <b>{len(d["qs"])} questions</b> from the 2020–2025 in-course and final papers, sorted by chapter and topic. Every question has a full solution. Open a solution only after you have tried the question yourself; each chapter heading links to the lecture that teaches the theory.</p>')
    out.append('<div class="callout key"><span class="ct">Conventions</span><ul><li>Phasor magnitudes are <b>rms</b> unless the question says peak; angles are in degrees.</li><li>Every number was computed by a program and checked a second way (for example mesh against nodal analysis), so rounding is the only source of small differences from other books.</li><li>A question that appears in more than one paper is listed once, with every paper it appeared in.</li><li>The circuits are not redrawn from the exam papers; each solution states the circuit it uses in words, and gives the key diagrams (phasors, waveforms, Bode plots, response curves) in its own figures.</li></ul></div>')
    flags = [(i, FLAGS[i]) for i in sorted(FLAGS, key=lambda s: [int(x) for x in s.split('.')])]
    if flags:
        out.append('<div class="callout warn" id="care"><span class="ct">Read with care: scans that are cut off or unclear</span><p>In these questions part of the figure or a value was missing or hard to read in the scanned question paper. The solution then shows the method in general form, or states clearly which reading was used. If you have the original figure, check these first.</p><ul>')
        for i, msg in flags:
            msg = html.escape(msg.split(':', 1)[1].strip() if ':' in msg else msg, quote=False)
            msg = re.sub(r'\b([A-Za-z])_([A-Za-z0-9]+)\b', r'\1<sub>\2</sub>', msg)
            out.append(f'<li><a href="#q-{i.replace(".", "-")}"><b>Q {i}</b></a>: {msg}</li>')
        out.append('</ul></div>')
    out.append('<p class="qdisc">Unofficial study notes. The solutions are worked out independently and are not the marking scheme of the course.</p>')
    out.append('</section>')

    for c, ctitle in d['chap'].items():
        topics = [t for t in d['topic'] if t.split('.')[0] == c and t in byt]
        n = sum(len(byt[t]) for t in topics)
        out.append(f'<section class="sec" id="ch-{c}"><h2><span class="n">{c}</span>{html.escape(ctitle)}</h2>')
        out.append(f'<p class="qmeta"><a class="qlec" href="/lecture/{LEC[c]}">Revise: Lecture {LEC[c]}</a> · {n} questions in {len(topics)} topics</p>')
        out.append('<ul class="qtopics">' + ''.join(f'<li><a href="#t-{t.replace(".", "-")}">{t} {html.escape(d["topic"][t])}</a> <span>{len(byt[t])}</span></li>' for t in topics) + '</ul>')
        for t in topics:
            out.append(f'<h3 id="t-{t.replace(".", "-")}">{t} {html.escape(d["topic"][t])}</h3>')
            for q in byt[t]:
                qid = q['id']
                srcs = src_html(q['src'])
                first = srcs[0].split(' · ')
                tag = f'{first[0]} · {first[-1]}' if len(first) >= 2 else srcs[0]
                if len(srcs) > 1:
                    tag += f' (+{len(srcs) - 1} more)'
                flagged = ' qflag' if qid in FLAGS else ''
                out.append(f'<div class="example qcard{flagged}" id="q-{qid.replace(".", "-")}"><div class="eh"><b>Q {qid}</b><span>{html.escape(tag)}</span></div><div class="eb">')
                out.append(f'<div class="qtext">{question_html(q)}</div>')
                out.append('<p class="qsrc">Asked in: ' + '; '.join(html.escape(s) for s in srcs) + '</p>' if len(srcs) > 1 else f'<p class="qsrc">Asked in: {html.escape(srcs[0])}</p>')
                out.append(SOL[qid])
                out.append('</div></div>')
        out.append('</section>')
    text = '\n'.join(out) + '\n'
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'w').write(text)
    print('wrote', os.path.normpath(OUT), len(text) // 1024, 'KB;', len(d['qs']), 'questions;', len(flags), 'flags')


if __name__ == '__main__':
    build()
