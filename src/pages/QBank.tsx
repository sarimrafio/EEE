import {useCallback, useEffect, useMemo, useRef, useState, type MouseEvent} from 'react';
import {useLocation, useNavigate} from 'react-router-dom';
import {Button} from '@astryxdesign/core/Button';
import {HStack, VStack} from '@astryxdesign/core/Stack';
import {Heading, Text} from '@astryxdesign/core/Text';
import {hasQbank, headingsOf, loadBody} from '../lib/content';
import {enhance} from '../lib/enhance';

const ALL = 'all';

export function QBankPage() {
  const [html, setHtml] = useState<string | null>(null);
  const [chapter, setChapter] = useState<string>(ALL);
  const ref = useRef<HTMLElement>(null);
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

  /* show one chapter, or all of them */
  useEffect(() => {
    const root = ref.current;
    if (!root) return;
    root.querySelectorAll<HTMLElement>('section.sec').forEach((s) => {
      const isChapter = s.id.startsWith('ch-');
      s.hidden = chapter !== ALL && isChapter && s.id !== chapter;
    });
  }, [chapter, html]);

  /* open a deep link such as /question-bank#q-2-1-1 once the page body has loaded */
  useEffect(() => {
    if (!html || !hash) return;
    const t = window.setTimeout(() => document.getElementById(hash.slice(1))?.scrollIntoView({block: 'start'}), 150);
    return () => window.clearTimeout(t);
  }, [html, hash]);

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
      if (target && sec && sec.id !== chapter && chapter !== ALL && sec.id.startsWith('ch-')) {
        e.preventDefault();
        setChapter(ALL);
        window.setTimeout(() => target.scrollIntoView({block: 'start'}), 80);
      }
    }
  };

  return (
    <section className="page">
      <VStack gap={6} paddingBlock={8}>
        <VStack gap={3}>
          <Text type="label" color="accent">
            Question bank
          </Text>
          <Heading level={1}>Chapter-wise question bank with solutions</Heading>
          <Text type="large" color="secondary" as="p">
            Every past-paper question from 2020 to 2025, sorted by chapter and topic, each with a full worked solution.
          </Text>
        </VStack>
        {hasQbank && html ? (
          <>
            <HStack gap={2} wrap="wrap" vAlign="center">
              <Button label="All chapters" variant={chapter === ALL ? 'primary' : 'secondary'} onClick={() => setChapter(ALL)} />
              {chapters.map((h) => (
                <Button key={h.id} label={h.label} variant={chapter === h.id ? 'primary' : 'secondary'} onClick={() => setChapter(h.id)} />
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
