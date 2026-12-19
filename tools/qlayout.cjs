/* Per-question layout for the question bank (run after `npm run content && npx vite build` with `vite preview` on :4173):
     NODE_PATH=... node tools/qlayout.cjs
   For every card it measures the question column and the solution column on a laptop (1920), a small laptop (1280)
   and a tablet (820), tries each column ratio / split solution / diagram placement, and writes content/qlayout.json.
   `npm run content` then bakes the choice into the pages as classes. */
const puppeteer = require('puppeteer-core');
const fs = require('fs');
const path = require('path');
const OUT = path.join(__dirname, '..', 'content', 'qlayout.json');
const SIZES = [
  {p: 'L', w: 1920, h: 1000, ratios: [0, 1, 2, 3, 4, 5], sc: true, fg: true},
  {p: 'M', w: 1280, h: 900, ratios: [0, 1, 2, 3, 4, 5], sc: true, fg: true},
  {p: 'S', w: 820, h: 1180, ratios: [2, 3, 4], sc: false},
];

async function measure(browser, size) {
  const page = await browser.newPage();
  await page.setViewport({width: size.w, height: size.h});
  await page.goto('http://localhost:4173/question-bank', {waitUntil: 'networkidle0'});
  await new Promise((r) => setTimeout(r, 2500));
  const res = await page.evaluate((size) => {
    const grids = [...document.querySelectorAll('.qgrid')];
    const p = size.p;
    const ids = grids.map((g) => g.closest('.qcard').id);
    // 1. tight viewBox for every diagram (document order within the card)
    const vb = grids.map((g) => [...g.closest('.qcard').querySelectorAll('figure.fig > svg')].map((s) => {
      const orig = s.getAttribute('viewBox');
      if (!s.getClientRects().length) return orig;
      const b = s.getBBox(); const pad = 14;
      const t = `${+(b.x - pad).toFixed(1)} ${+(b.y - pad).toFixed(1)} ${+(b.width + 2 * pad).toFixed(1)} ${+(b.height + 2 * pad).toFixed(1)}`;
      s.setAttribute('viewBox', t);
      return t;
    }));
    // 2. try every setting on every card (one layout pass per setting)
    const all = (cls) => (g) => [...g.classList].filter((c) => c.startsWith('q' + p)).forEach((c) => g.classList.remove(c));
    const hasSol = grids.map((g) => !!g.querySelector('figure[data-sol]'));
    const best = {0: grids.map(() => ({score: 1e9})), 1: grids.map(() => ({score: 1e9}))};
    for (const mv of [0, 1]) {
      for (const r of size.ratios) for (const sc of (size.sc ? [false, true] : [false])) for (const fg of (size.fg ? [false, true] : [false])) {
        const skip = [];
        grids.forEach((g, i) => {
          if (mv && !hasSol[i]) return;
          [...g.classList].filter((c) => c.startsWith('q' + p)).forEach((c) => g.classList.remove(c));
          g.classList.add(`q${p}r${r}`);
          if (sc) g.classList.add(`q${p}sc`);
          const left = g.firstElementChild, right = g.lastElementChild;
          const det = right.querySelector(':scope > details');
          g.querySelectorAll('figure[data-sol]').forEach((f) => (mv ? right.insertBefore(f, det) : left.appendChild(f)));
          if (fg) { if (left.querySelectorAll(':scope > figure.fig').length >= 2) g.classList.add(`q${p}fg`); else skip[i] = true; }
        });
        const hs = grids.map((g) => [g.firstElementChild.offsetHeight, g.lastElementChild.offsetHeight]);
        hs.forEach(([hl, hr], i) => {
          if (mv && !hasSol[i]) return;
          if (skip[i]) return;
          const score = Math.abs(hl - hr) + 0.25 * Math.max(hl, hr);
          if (score < best[mv][i].score - 2) best[mv][i] = {score, r, sc, fg, hl, hr};
        });
      }
    }
    // 3. stacked layout (question and diagrams in one row, solution full width below): blank = space under the short text box
    const stack = grids.map((g, i) => {
      [...g.classList].filter((c) => c.startsWith('q' + p)).forEach((c) => g.classList.remove(c));
      g.classList.add(`q${p}stack`); if (size.sc) g.classList.add(`q${p}sc`);
      const left = g.firstElementChild;
      g.querySelectorAll('figure[data-sol]').forEach((f) => left.appendChild(f));
      return null;
    });
    const sb = grids.map((g) => {
      const left = g.firstElementChild, q = left.querySelector(':scope > .qtext');
      const figs = left.querySelectorAll(':scope > figure.fig').length;
      return figs ? Math.max(0, left.offsetHeight - q.offsetHeight - 24) : 0;
    });
    const stepsy = grids.map((g) => g.querySelectorAll('.qright .dbody ol.steps > li').length >= 4 && !g.querySelector('.qright .dbody table'));
    return {ids, vb, best, hasSol, sb, stepsy};
  }, size);
  await page.close();
  return res;
}

(async () => {
  const browser = await puppeteer.launch({executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-gpu'], headless: 'new'});
  const per = [];
  for (const s of SIZES) per.push(await measure(browser, s));
  await browser.close();
  const out = {};
  per[0].ids.forEach((id, i) => {
    // answer diagrams go beside the solution or under the question: one choice, the better on the whole
    const tot = (mv) => per.reduce((a, m) => a + (m.best[mv][i].score < 1e9 ? m.best[mv][i].score : 1e6), 0);
    const mv = per[0].hasSol[i] && tot(1) < tot(0) - 20 ? 1 : 0;
    const cls = [];
    per.forEach((m, k) => {
      const b = m.best[mv][i], p = SIZES[k].p; const start = cls.length;
      cls.push(`q${p}r${b.r}`);
      if (b.sc) cls.push(`q${p}sc`);
      if (b.fg) cls.push(`q${p}fg`);
      const ratio = Math.max(b.hl, b.hr) / Math.max(1, Math.min(b.hl, b.hr));
      const side = Math.abs(b.hl - b.hr), sbk = m.sb[i];
      if (side > 150) { cls.length = start; cls.push(`q${p}stack`); if (SIZES[k].sc && m.stepsy[i]) cls.push(`q${p}sc`); return; }
      if (ratio <= 1.8) cls.push(`q${p}fill`);
      else if (b.hl < b.hr) cls.push(`q${p}pin`);
      if (b.fg) { const j = cls.indexOf(`q${p}fill`); if (j >= 0) cls.splice(j, 1); }
    });
    out[id] = {mv, cls, vb: per[0].vb[i]};
  });
  fs.writeFileSync(OUT, JSON.stringify(out));
  const n = Object.keys(out).length;
  console.log('wrote', OUT, n, 'cards;', Object.values(out).filter((v) => v.mv).length, 'with diagrams beside the solution');
})();
