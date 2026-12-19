/* Shrinks anything that is wider than its box (display maths, long inline maths, tables) so the whole of it is
   visible and nothing needs a horizontal scroll bar. Re-fits on resize, when a solution is opened, or when a filter
   shows or hides cards. */
const SEL = '.katex-display, .mscroll, .tablewrap';

function inner(el: HTMLElement): HTMLElement | null {
  if (el.classList.contains('tablewrap')) return el.querySelector<HTMLElement>(':scope > table');
  if (el.classList.contains('katex-display')) return el.querySelector<HTMLElement>(':scope > .katex');
  return el.firstElementChild as HTMLElement | null;
}

export function attachFit(root: HTMLElement): () => void {
  let raf = 0;
  const run = () => {
    raf = 0;
    const els = [...root.querySelectorAll<HTMLElement>(SEL)];
    const kids = els.map(inner);
    kids.forEach((k) => { if (k && k.style.zoom) k.style.zoom = ''; });
    const widths = els.map((el, i) => (kids[i] && el.clientWidth > 0 ? [el.clientWidth, el.scrollWidth] : null));
    widths.forEach((w, i) => {
      const k = kids[i];
      if (!k || !w || w[1] <= w[0] + 1) return;
      k.style.zoom = String(Math.max(0.2, (w[0] / w[1]) * 0.985));
    });
  };
  const queue = () => { if (!raf) raf = requestAnimationFrame(run); };
  const ro = new ResizeObserver(queue);
  ro.observe(root);
  const mo = new MutationObserver(queue);
  mo.observe(root, {attributes: true, attributeFilter: ['hidden', 'open', 'class'], subtree: true, childList: true});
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
