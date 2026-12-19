/* Shrinks anything that is wider than its box (display maths, long inline maths, tables) so the whole of it is
   visible and nothing needs a horizontal scroll bar. Re-fits on resize, when a solution is opened, or when a filter
   shows or hides cards. */
const SEL = '.katex-display, .mscroll, .tablewrap';

function inner(el: HTMLElement): HTMLElement | null {
  if (el.classList.contains('tablewrap')) return el.querySelector<HTMLElement>(':scope > table');
  if (el.classList.contains('katex-display')) return el.querySelector<HTMLElement>(':scope > .katex');
  return el.firstElementChild as HTMLElement | null;
}

const TABLE_MIN = 0.8;

/* a table that would have to shrink a lot becomes one block per row, each cell labelled by its column head */
function stack(table: HTMLElement, wrap: HTMLElement) {
  const rows = [...table.querySelectorAll<HTMLElement>('tr')];
  const headRow = table.querySelector<HTMLElement>('thead tr') ?? (rows[0] && [...rows[0].children].every((c) => c.tagName === 'TH') ? rows[0] : null);
  const heads = headRow ? [...headRow.children].map((h) => (h.textContent ?? '').trim()) : [];
  rows.forEach((tr) => {
    if (tr === headRow) { tr.classList.add('tstack-head'); return; }
    [...tr.children].forEach((c, j) => (c as HTMLElement).setAttribute('data-label', heads[j] ?? ''));
  });
  table.classList.add('tstack');
  if (wrap.scrollWidth > wrap.clientWidth + 1) table.style.zoom = String(Math.max(0.5, (wrap.clientWidth / wrap.scrollWidth) * 0.985));
}

export function attachFit(root: HTMLElement): () => void {
  let raf = 0;
  const run = () => {
    raf = 0;
    const els = [...root.querySelectorAll<HTMLElement>(SEL)];
    const kids = els.map(inner);
    kids.forEach((k) => { if (k) { if (k.style.zoom) k.style.zoom = ''; k.classList.remove('tstack'); k.querySelectorAll('.tstack-head').forEach((r) => r.classList.remove('tstack-head')); } });
    const widths = els.map((el, i) => (kids[i] && el.clientWidth > 0 ? [el.clientWidth, el.scrollWidth] : null));
    widths.forEach((w, i) => {
      const k = kids[i];
      if (!k || !w || w[1] <= w[0] + 1) return;
      const z = (w[0] / w[1]) * 0.985;
      if (z < TABLE_MIN && k.tagName === 'TABLE') { stack(k, els[i]); return; }
      k.style.zoom = String(Math.max(0.2, z));
    });
  };
  const queue = () => { if (!raf) raf = requestAnimationFrame(run); };
  const ro = new ResizeObserver(queue);
  ro.observe(root);
  const mo = new MutationObserver(queue);
  mo.observe(root, {attributes: true, attributeFilter: ['hidden', 'open'], subtree: true, childList: true});
  root.addEventListener('toggle', queue, true);
  window.addEventListener('resize', queue);
  document.fonts?.ready.then(queue);
  queue();
  return () => {
    ro.disconnect(); mo.disconnect();
    root.removeEventListener('toggle', queue, true);
    window.removeEventListener('resize', queue);
    if (raf) cancelAnimationFrame(raf);
  };
}
