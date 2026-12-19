/* Diagram zoom for the generated pages.
   - mouse: a magnifier lens follows the pointer over any diagram
   - click, tap or Enter: the diagram opens large, with wheel/pinch zoom, drag to move, double-click to toggle, Esc to close */

const LENS = 230; // lens diameter in px
const LENS_ZOOM = 2.6;
const SELECTOR = 'figure.fig > svg';

export function attachZoom(root: HTMLElement): () => void {
  let lens: HTMLElement | null = null;
  let lensSvg: SVGSVGElement | null = null;
  let lensFor: SVGSVGElement | null = null;
  let box: HTMLElement | null = null;
  let returnFocus: HTMLElement | null = null;

  const hideLens = () => {
    lens?.remove();
    lens = null;
    lensSvg = null;
    lensFor = null;
  };

  const showLens = (svg: SVGSVGElement, e: PointerEvent) => {
    const r = svg.getBoundingClientRect();
    if (lensFor !== svg) {
      hideLens();
      lens = document.createElement('div');
      lens.className = 'prose zlens';
      lensSvg = svg.cloneNode(true) as SVGSVGElement;
      lensSvg.removeAttribute('role');
      lensSvg.setAttribute('aria-hidden', 'true');
      lensSvg.style.cssText = `position:absolute;display:block;max-height:none;width:${r.width * LENS_ZOOM}px;height:${r.height * LENS_ZOOM}px;`;
      lens.appendChild(lensSvg);
      root.appendChild(lens);
      lensFor = svg;
    }
    if (!lens || !lensSvg) return;
    const x = e.clientX - r.left;
    const y = e.clientY - r.top;
    lensSvg.style.left = `${LENS / 2 - x * LENS_ZOOM}px`;
    lensSvg.style.top = `${LENS / 2 - y * LENS_ZOOM}px`;
    lens.style.left = `${e.clientX - LENS / 2}px`;
    lens.style.top = `${e.clientY - LENS / 2}px`;
  };

  const onMove = (e: PointerEvent) => {
    if (e.pointerType !== 'mouse' || box) return;
    const t = e.target as Element | null;
    const svg = t?.closest?.(SELECTOR) as SVGSVGElement | null;
    if (svg && root.contains(svg)) showLens(svg, e);
    else hideLens();
  };

  /* ---------- enlarged view ---------- */
  const close = () => {
    box?.remove();
    box = null;
    document.removeEventListener('keydown', onKey, true);
    returnFocus?.focus?.();
  };
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      close();
    }
  };

  const open = (fig: HTMLElement) => {
    const src = fig.querySelector<SVGSVGElement>(':scope > svg');
    if (!src || box) return;
    hideLens();
    returnFocus = document.activeElement as HTMLElement | null;
    const capEl = fig.querySelector('figcaption')?.cloneNode(true) as HTMLElement | undefined;
    capEl?.querySelectorAll('.katex-mathml').forEach((n) => n.remove()); // keep the typeset maths, drop its hidden MathML copy
    box = document.createElement('div');
    box.className = 'prose zbox';
    box.setAttribute('role', 'dialog');
    box.setAttribute('aria-modal', 'true');
    box.setAttribute('aria-label', src.getAttribute('aria-label') || 'Diagram');
    box.innerHTML =
      '<div class="zbar"><span class="zcap"></span><span class="zbtns">' +
      '<button type="button" data-z="out" aria-label="Zoom out">−</button>' +
      '<button type="button" data-z="in" aria-label="Zoom in">+</button>' +
      '<button type="button" data-z="fit">Reset</button>' +
      '<button type="button" data-z="x" class="zx">Close</button></span></div>' +
      '<div class="zstage"><figure class="fig"></figure></div>' +
      '<p class="zhint">Scroll or pinch to zoom · drag to move · double-click to zoom · Esc to close</p>';
    const zcap = box.querySelector('.zcap') as HTMLElement;
    if (capEl) zcap.innerHTML = capEl.innerHTML;
    else zcap.textContent = src.getAttribute('aria-label') ?? '';
    const stage = box.querySelector('.zstage') as HTMLElement;
    const holder = box.querySelector('figure') as HTMLElement;
    const svg = src.cloneNode(true) as SVGSVGElement;
    svg.style.maxHeight = 'none';
    holder.appendChild(svg);
    root.appendChild(box);

    let s = 1;
    let tx = 0;
    let ty = 0;
    const apply = () => {
      holder.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`;
    };
    const fit = () => {
      const vb = svg.viewBox.baseVal;
      const aspect = vb && vb.width ? vb.height / vb.width : 0.6;
      const w = Math.min(stage.clientWidth * 0.96, (stage.clientHeight * 0.94) / aspect);
      holder.style.width = `${Math.max(280, w)}px`;
      s = 1;
      tx = (stage.clientWidth - holder.offsetWidth) / 2;
      ty = (stage.clientHeight - holder.offsetHeight) / 2;
      apply();
    };
    const zoomAt = (f: number, cx: number, cy: number) => {
      const ns = Math.min(8, Math.max(0.5, s * f));
      const k = ns / s;
      tx = cx - (cx - tx) * k;
      ty = cy - (cy - ty) * k;
      s = ns;
      apply();
    };
    const center = () => [stage.clientWidth / 2, stage.clientHeight / 2];

    fit();
    stage.addEventListener(
      'wheel',
      (e) => {
        e.preventDefault();
        const r = stage.getBoundingClientRect();
        zoomAt(e.deltaY < 0 ? 1.15 : 1 / 1.15, e.clientX - r.left, e.clientY - r.top);
      },
      {passive: false},
    );
    /* drag with one pointer, pinch with two */
    const ptrs = new Map<number, {x: number; y: number}>();
    let pinch = 0;
    stage.addEventListener('pointerdown', (e) => {
      stage.setPointerCapture(e.pointerId);
      ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
      if (ptrs.size === 2) {
        const [a, b] = [...ptrs.values()];
        pinch = Math.hypot(a.x - b.x, a.y - b.y);
      }
    });
    stage.addEventListener('pointermove', (e) => {
      const p = ptrs.get(e.pointerId);
      if (!p) return;
      if (ptrs.size === 2) {
        ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
        const [a, b] = [...ptrs.values()];
        const d = Math.hypot(a.x - b.x, a.y - b.y);
        const r = stage.getBoundingClientRect();
        if (pinch > 0) zoomAt(d / pinch, (a.x + b.x) / 2 - r.left, (a.y + b.y) / 2 - r.top);
        pinch = d;
      } else {
        tx += e.clientX - p.x;
        ty += e.clientY - p.y;
        ptrs.set(e.pointerId, {x: e.clientX, y: e.clientY});
        apply();
      }
    });
    const up = (e: PointerEvent) => {
      ptrs.delete(e.pointerId);
      pinch = 0;
    };
    stage.addEventListener('pointerup', up);
    stage.addEventListener('pointercancel', up);
    stage.addEventListener('dblclick', (e) => {
      const r = stage.getBoundingClientRect();
      if (s > 1.2) fit();
      else zoomAt(2.5, e.clientX - r.left, e.clientY - r.top);
    });
    box.addEventListener('click', (e) => {
      const z = (e.target as HTMLElement).closest('button')?.dataset.z;
      if (z === 'x') close();
      else if (z === 'fit') fit();
      else if (z === 'in') zoomAt(1.3, ...(center() as [number, number]));
      else if (z === 'out') zoomAt(1 / 1.3, ...(center() as [number, number]));
      else if (e.target === box) close();
    });
    document.addEventListener('keydown', onKey, true);
    (box.querySelector('.zx') as HTMLElement).focus();
  };

  const onClick = (e: MouseEvent) => {
    const t = e.target as Element | null;
    if (!t || box) return;
    const btn = t.closest('button.zopen');
    const fig = (btn ?? t.closest(SELECTOR))?.closest('figure.fig') as HTMLElement | null;
    if (fig && root.contains(fig) && !t.closest('a')) open(fig);
  };

  /* a real button in each figure, so the zoom is reachable from the keyboard and clear on touch screens */
  const addButtons = () => {
    root.querySelectorAll<HTMLElement>('figure.fig').forEach((f) => {
      if (f.querySelector(':scope > button.zopen') || !f.querySelector(':scope > svg')) return;
      const b = document.createElement('button');
      b.type = 'button';
      b.className = 'zopen';
      b.setAttribute('aria-label', 'Enlarge this diagram');
      b.title = 'Enlarge';
      b.textContent = '⤢';
      f.appendChild(b);
    });
  };
  addButtons();
  const mo = new MutationObserver(() => addButtons());
  mo.observe(root, {childList: true, subtree: true});

  root.addEventListener('pointermove', onMove);
  root.addEventListener('pointerleave', hideLens);
  root.addEventListener('click', onClick);
  return () => {
    mo.disconnect();
    root.removeEventListener('pointermove', onMove);
    root.removeEventListener('pointerleave', hideLens);
    root.removeEventListener('click', onClick);
    hideLens();
    close();
  };
}
