import {useCallback, useEffect, useMemo, useRef, useState, type MouseEvent} from 'react';
import {useLocation, useNavigate} from 'react-router-dom';
import {Button} from '@astryxdesign/core/Button';
import {HStack, VStack} from '@astryxdesign/core/Stack';
import {Heading, Text} from '@astryxdesign/core/Text';
import {hasQbank, headingsOf, loadBody} from '../lib/content';
import {enhance} from '../lib/enhance';
import {attachZoom} from '../lib/zoom';

const ALL = 'all';

/** the section heading text ends with "Priority N"; the button shows it as P1/P2/P3 */
const short = (label: string) => label.replace(/\s*Priority\s+(\d)\s*$/, ' · P$1').replace(/\s*[(:][^·]*(?= · P\d)/, '');
const prioOf = (label: string) => /Priority\s+(\d)\s*$/.exec(label)?.[1] ?? '';

export function QBankPage() {
  const [html, setHtml] = useState<string | null>(null);
  const [chapter, setChapter] = useState<string>(ALL);
  const [prio, setPrio] = useState<string>(ALL);
  const ref = useRef<HTMLElement>(null);
  /* hover magnifier and click-to-enlarge on every diagram */
  useEffect(() => (html && ref.current ? attachZoom(ref.current) : undefined), [html]);

  const refitRef = useRef<(() => void) | null>(null);
  const navigate = useNavigate();
  const {hash} = useLocation();

  useEffect(() => {
    void loadBody('qbank')?.then(setHtml);
  }, []);

  useEffect(() => {
    const root = ref.current;
    if (!html || !root) return;
    void enhance(root, null).then(() => {
      /* a long formula written inline would be cut off on a narrow screen: let it scroll on its own line */
      root.querySelectorAll<HTMLElement>('.katex').forEach((k) => {
        if (k.parentElement?.classList.contains('katex-display') || k.parentElement?.classList.contains('mscroll')) return;
        const tex = k.querySelector('annotation')?.textContent ?? '';
        if (tex.length < 70) return;
        const wrap = document.createElement('span');
        wrap.className = 'mscroll';
        k.replaceWith(wrap);
        wrap.appendChild(k);
      });
    });
  }, [html]);

  const chapters = useMemo(() => (html ? headingsOf(html).filter((h) => h.id.startsWith('ch-')) : []), [html]);
  const shown = useMemo(() => chapters.filter((h) => prio === ALL || prioOf(h.label) === prio), [chapters, prio]);

  /* show one chapter, or all of them */
  useEffect(() => {
    const root = ref.current;
    if (!root) return;
    root.querySelectorAll<HTMLElement>('section.sec').forEach((s) => {
      const isChapter = s.id.startsWith('ch-');
      const inPrio = prio === ALL || shown.some((h) => h.id === s.id);
      s.hidden = isChapter && ((chapter !== ALL && s.id !== chapter) || !inPrio);
    });
    const id = window.setTimeout(() => refitRef.current?.(), 0); // diagrams of a chapter that just appeared
    return () => window.clearTimeout(id);
  }, [chapter, prio, shown, html]);

  /* open a deep link such as /question-bank#q-2-1-1 once the page body has loaded */
  useEffect(() => {
    if (!html || !hash) return;
    const t = window.setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView({block: 'start'}), 150);
    return () => window.clearTimeout(t);
  }, [html, hash]);

  /* laptops and tablets: the solution sits beside its question, so open the solutions to start with and
     trim the empty margin round each diagram, which lets it stay legible in the narrower column */
  useEffect(() => {
    const root = ref.current;
    if (!html || !root) return;
    const mq = window.matchMedia('(min-width: 720px)');
    const fit = () => {
      root.querySelectorAll<SVGSVGElement>('.qgrid figure.fig > svg').forEach((svg) => {
        const orig = svg.dataset.vb ?? svg.getAttribute('viewBox') ?? '';
        svg.dataset.vb = orig;
        if (!mq.matches) {
          svg.setAttribute('viewBox', orig);
          return;
        }
        if (svg.dataset.tight) {
          svg.setAttribute('viewBox', svg.dataset.tight);
          return;
        }
        if (!svg.getClientRects().length) return; // inside a closed solution: nothing to measure yet
        try {
          const b = svg.getBBox();
          const pad = 14;
          if (b.width > 0 && b.height > 0) {
            svg.dataset.tight = `${b.x - pad} ${b.y - pad} ${b.width + 2 * pad} ${b.height + 2 * pad}`;
            svg.setAttribute('viewBox', svg.dataset.tight);
          }
        } catch {
          /* not rendered: keep the full viewBox */
        }
      });
    };
    /* no blank areas: per card, pick the column widths that make the two columns closest in height and let
       the shorter side stretch to fill; when no ratio gets them close, pin the question beside a long solution */
    const stick = () => {
      const grids = [...root.querySelectorAll<HTMLElement>('.qgrid')];
      if (!mq.matches) {
        grids.forEach((g) => {
          g.style.removeProperty('--qcols');
          g.classList.remove('qfill', 'qpin');
        });
        return;
      }
      const wide = window.innerWidth >= 1060;
      const options = wide
        ? ['minmax(0,3fr) minmax(0,8fr)', 'minmax(0,4fr) minmax(0,7fr)', 'minmax(0,5fr) minmax(0,6fr)', 'minmax(0,1fr) minmax(0,1fr)', 'minmax(0,6fr) minmax(0,5fr)', 'minmax(0,7fr) minmax(0,4fr)']
        : ['minmax(0,5fr) minmax(0,6fr)', 'minmax(0,1fr) minmax(0,1fr)', 'minmax(0,6fr) minmax(0,5fr)'];
      type Best = {h: number; r: number; hl: number; hr: number; o: string};
      /* try every column ratio on the given cards (one layout pass per ratio) and return the best for each */
      const search = (gs: HTMLElement[]): Best[] => {
        const out: Best[] = gs.map(() => ({h: Infinity, r: 1, hl: 0, hr: 0, o: options[0]}));
        options.forEach((o) => {
          gs.forEach((g) => g.style.setProperty('--qcols', o));
          const hs = gs.map((g) => [(g.firstElementChild as HTMLElement).offsetHeight, (g.lastElementChild as HTMLElement).offsetHeight]);
          hs.forEach(([hl, hr], i) => {
            const h = Math.max(hl, hr);
            if (h < out[i].h - 4) out[i] = {h, r: h / Math.max(1, Math.min(hl, hr)), hl, hr, o};
          });
        });
        return out;
      };
      grids.forEach((g) => {
        g.classList.remove('qfill', 'qpin');
        // answer diagrams go back under the question before measuring
        const left = g.firstElementChild as HTMLElement;
        const right = g.lastElementChild as HTMLElement;
        right.querySelectorAll<HTMLElement>(':scope > figure[data-sol]').forEach((f) => left.appendChild(f));
      });
      let best = search(grids);
      /* a question column much taller than its solution: send the answer diagrams over to the solution side */
      const movable = grids.map((g, i) => i).filter((i) => best[i].hl > best[i].hr * 1.3 && grids[i].querySelector(':scope > .qleft > figure[data-sol]'));
      if (movable.length) {
        const moved = movable.map((i) => grids[i]);
        moved.forEach((g) => {
          const right = g.lastElementChild as HTMLElement;
          const details = right.querySelector(':scope > details');
          g.querySelectorAll<HTMLElement>(':scope > .qleft > figure[data-sol]').forEach((f) => right.insertBefore(f, details));
        });
        const again = search(moved);
        again.forEach((b, k) => {
          const i = movable[k];
          if (b.h < best[i].h - 8) best[i] = b;
          else {
            const left = moved[k].firstElementChild as HTMLElement; // no gain: put them back
            (moved[k].lastElementChild as HTMLElement).querySelectorAll<HTMLElement>(':scope > figure[data-sol]').forEach((f) => left.appendChild(f));
          }
        });
      }
      grids.forEach((g, i) => {
        g.style.setProperty('--qcols', best[i].o);
        const {r} = best[i];
        // similar heights: the shorter side stretches to fill; a long solution beside a short question keeps the question pinned
        if (r <= 1.8) g.classList.add('qfill');
        else if (best[i].hl < best[i].hr) g.classList.add('qpin');
      });
    };
    let pending = 0;
    const refit = () => {
      // many solutions can open at once (Expand all): do the work once, after they have
      window.clearTimeout(pending);
      pending = window.setTimeout(() => {
        fit();
        stick();
      }, 60);
    };
    refitRef.current = refit;
    const id = window.setTimeout(() => {
      if (mq.matches) {
        root.querySelectorAll<HTMLDetailsElement>('details.solution').forEach((d) => {
          d.open = true;
        });
      }
      refit();
    }, 0);
    mq.addEventListener('change', refit);
    window.addEventListener('resize', refit);
    root.addEventListener('toggle', refit, true); // a solution opened later: trim its diagrams then
    return () => {
      window.clearTimeout(id);
      window.clearTimeout(pending);
      refitRef.current = null;
      mq.removeEventListener('change', refit);
      window.removeEventListener('resize', refit);
      root.removeEventListener('toggle', refit, true);
    };
  }, [html]);

  const setAll = useCallback((open: boolean) => {
    ref.current?.querySelectorAll<HTMLDetailsElement>('details.solution').forEach((d) => {
      d.open = open;
    });
  }, []);

  /* internal links inside the generated page: no full reload; jump links reveal a hidden chapter */
  const onClick = (e: MouseEvent<HTMLElement>) => {
    const a = (e.target as HTMLElement).closest('a');
    const href = a?.getAttribute('href');
    if (!a || !href) return;
    if (href.startsWith('/') && !href.startsWith('//')) {
      e.preventDefault();
      navigate(href);
    } else if (href.startsWith('#')) {
      const target = document.getElementById(href.slice(1));
      const sec = target?.closest('section.sec');
      if (target && sec && sec.id.startsWith('ch-') && (sec as HTMLElement).hidden) {
        e.preventDefault();
        setChapter(ALL);
        setPrio(ALL);
        window.setTimeout(() => target.scrollIntoView({block: 'start'}), 80);
      }
    }
  };

  return (
    <section className="page page-wide">
      <VStack gap={6} paddingBlock={8}>
        <VStack gap={3}>
          <Text type="label" color="accent">
            Question bank
          </Text>
          <Heading level={1}>Question bank with worked solutions</Heading>
          <Text type="large" color="secondary" as="p">
            The revised bank: 128 past-paper questions in 9 categories, ranked by how often they are asked (P1 first). Every circuit, phasor diagram and waveform is redrawn, and every question has a full worked solution.
          </Text>
        </VStack>
        {hasQbank && html ? (
          <>
            <HStack gap={2} wrap="wrap" vAlign="center">
              <Text type="label" color="secondary">
                Priority
              </Text>
              {[ALL, '1', '2', '3'].map((p) => (
                <Button
                  key={p}
                  label={p === ALL ? 'All' : `P${p}`}
                  variant={prio === p ? 'primary' : 'secondary'}
                  onClick={() => {
                    setPrio(p);
                    setChapter(ALL);
                  }}
                />
              ))}
            </HStack>
            <HStack gap={2} wrap="wrap" vAlign="center">
              <Button label="All categories" variant={chapter === ALL ? 'primary' : 'secondary'} onClick={() => setChapter(ALL)} />
              {shown.map((h) => (
                <Button key={h.id} label={short(h.label)} variant={chapter === h.id ? 'primary' : 'secondary'} onClick={() => setChapter(h.id)} />
              ))}
            </HStack>
            <HStack gap={2} wrap="wrap">
              <Button label="Expand all solutions" variant="ghost" onClick={() => setAll(true)} />
              <Button label="Collapse all solutions" variant="ghost" onClick={() => setAll(false)} />
            </HStack>
            <section className="prose qbank" ref={ref} onClick={onClick} dangerouslySetInnerHTML={{__html: html}} />
          </>
        ) : (
          <Text type="supporting">{hasQbank ? 'Loading the question bank…' : 'The question bank is not published yet.'}</Text>
        )}
      </VStack>
    </section>
  );
}
