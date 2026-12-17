import renderMathInElement from 'katex/contrib/auto-render';

/* The simulations are plain scripts (public/assets/js) that register themselves on window. */
type Win = Window & {
  W?: any;
  Widgets?: Record<string, (body: HTMLElement, root: HTMLElement) => void>;
};
const win = window as Win;

const loaded = new Map<string, Promise<void>>();

function loadScript(src: string): Promise<void> {
  let p = loaded.get(src);
  if (!p) {
    p = new Promise<void>((resolve) => {
      const s = document.createElement('script');
      s.src = src;
      s.onload = () => resolve();
      s.onerror = () => resolve(); // a lecture without simulations has no lecN.js
      document.head.appendChild(s);
    });
    loaded.set(src, p);
  }
  return p;
}

async function ensureWidgetScripts(lecture: number) {
  await loadScript('/assets/js/widgets-common.js');
  await loadScript(`/assets/js/lec${lecture}.js`);
}

const MATH = {
  delimiters: [
    {left: '$$', right: '$$', display: true},
    {left: '\\[', right: '\\]', display: true},
    {left: '$', right: '$', display: false},
    {left: '\\(', right: '\\)', display: false},
  ],
  throwOnError: false,
  ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code', 'svg'] as Array<keyof HTMLElementTagNameMap>,
};

function mountWidgets(root: HTMLElement) {
  const W = win.W;
  if (!W) return;
  root.querySelectorAll<HTMLElement>('.widget[data-w]').forEach((w) => {
    if (w.dataset.mounted) return;
    w.dataset.mounted = '1';
    const name = w.getAttribute('data-w') ?? '';
    const head = W.el('div', {class: 'wh'}, [
      W.el('span', {class: 'tag', text: 'Interactive'}),
      W.el('span', {class: 'wt', text: w.getAttribute('data-title') || name}),
    ]);
    const body = W.el('div', {class: 'wb'}) as HTMLElement;
    const desc = w.getAttribute('data-desc');
    if (desc) body.appendChild(W.el('p', {class: 'desc', html: desc}));
    w.appendChild(head);
    w.appendChild(body);
    const make = win.Widgets?.[name];
    if (make) {
      try {
        make(body, w);
      } catch (e) {
        console.error('widget ' + name, e);
        body.appendChild(W.el('p', {class: 'note', text: '(This simulation failed to load: ' + (e as Error).message + ')'}));
      }
    } else {
      body.appendChild(W.el('p', {class: 'note', text: 'Simulation "' + name + '" not found.'}));
    }
    renderMathInElement(body, {...MATH, delimiters: [{left: '$', right: '$', display: false}]});
  });
}

function wireQuizzes(root: HTMLElement) {
  root.querySelectorAll<HTMLElement>('.quizset').forEach((set) => {
    if (set.dataset.wired) return;
    set.dataset.wired = '1';
    const qs = [...set.querySelectorAll<HTMLElement>('.quiz')];
    const score = set.querySelector('.score');
    let correct = 0;
    let answered = 0;
    qs.forEach((q) => {
      const ans = q.getAttribute('data-ans');
      const buttons = [...q.querySelectorAll<HTMLButtonElement>('.opts button')];
      buttons.forEach((b) =>
        b.addEventListener('click', () => {
          if (q.classList.contains('done')) return;
          q.classList.add('done');
          answered++;
          const ok = b.getAttribute('data-k') === ans;
          if (ok) correct++;
          buttons.forEach((x) => {
            x.disabled = true;
            if (x.getAttribute('data-k') === ans) x.classList.add('ok');
          });
          if (!ok) b.classList.add('no');
          if (score) score.textContent = `Score: ${correct} / ${answered}` + (answered === qs.length ? '  · done' : '');
        }),
      );
    });
  });
}

/** Make a freshly inserted lecture body interactive: maths, simulations, quizzes. */
export async function enhance(root: HTMLElement, lecture: number | null) {
  try {
    renderMathInElement(root, MATH);
  } catch (e) {
    console.warn('math render failed', e);
  }
  wireQuizzes(root);
  if (lecture !== null) {
    await ensureWidgetScripts(lecture);
    mountWidgets(root);
  }
}
