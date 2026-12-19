import {useEffect, useMemo, useRef, useState} from 'react';
import {useNavigate, useParams} from 'react-router-dom';
import {CheckIcon} from '@heroicons/react/24/outline';
import {Button} from '@astryxdesign/core/Button';
import {Outline} from '@astryxdesign/core/Outline';
import {HStack, VStack} from '@astryxdesign/core/Stack';
import {Heading, Text} from '@astryxdesign/core/Text';
import {Token} from '@astryxdesign/core/Token';
import {Html} from '../components/Html';
import {headingsOf, lectures, loadBody} from '../lib/content';
import {enhance} from '../lib/enhance';
import {attachZoom} from '../lib/zoom';
import {attachFit} from '../lib/fit';
import {useStudied} from '../lib/progress';

export function LecturePage() {
  const {n} = useParams();
  const navigate = useNavigate();
  const lec = lectures.find((l) => String(l.n) === n);
  const [html, setHtml] = useState<string | null>(null);
  const bodyRef = useRef<HTMLDivElement>(null);
  const {isStudied, toggle} = useStudied();

  useEffect(() => {
    setHtml(null);
    if (lec?.built) void loadBody(lec.slug)?.then(setHtml);
  }, [lec]);

  useEffect(() => {
    if (html && lec && bodyRef.current) void enhance(bodyRef.current, lec.n);
  }, [html, lec]);

  useEffect(() => (html && bodyRef.current ? attachZoom(bodyRef.current) : undefined), [html]);
  useEffect(() => (html && bodyRef.current ? attachFit(bodyRef.current) : undefined), [html]);

  const headings = useMemo(() => (html ? headingsOf(html) : []), [html]);

  if (!lec || !lec.built) {
    return (
      <section className="page">
        <VStack gap={4} paddingBlock={10} hAlign="start">
          <Heading level={1}>{lec ? `Lecture ${lec.n}: ${lec.title}` : 'Lecture not found'}</Heading>
          <Text type="supporting">{lec ? 'This lecture is still being written.' : 'There is no lecture with that number.'}</Text>
          <Button label="Back to all lectures" onClick={() => navigate('/')} />
        </VStack>
      </section>
    );
  }

  const prev = lectures.find((l) => l.n === lec.n - 1);
  const next = lectures.find((l) => l.n === lec.n + 1);
  const studied = isStudied(lec.n);

  return (
    <section className="page">
      <section className="lec-layout">
        <aside className="lec-rail">{headings.length > 0 && <Outline items={headings} offset={72} label="On this page" />}</aside>
        <article className="lec-main">
          <VStack gap={8}>
          <VStack gap={4}>
            <Text type="label" color="accent">
              Lecture {lec.n}
            </Text>
            <Heading level={1}>{lec.title}</Heading>
            <Text type="large" color="secondary" as="p">
              {lec.lede}
            </Text>
            <HStack gap={2} wrap="wrap">
              {lec.reading.map((r) => (
                <Token key={r} label={r} />
              ))}
              <Token label={`Time ${lec.time}`} />
            </HStack>
            <VStack gap={2}>
              <Text type="label" color="secondary">
                After this lecture you can
              </Text>
              <ul className="goals-list">
                {lec.goals.map((g) => (
                  <li key={g}>
                    <Html html={g} />
                  </li>
                ))}
              </ul>
            </VStack>
          </VStack>
          {html ? <section className="prose" ref={bodyRef} dangerouslySetInnerHTML={{__html: html}} /> : <Text type="supporting">Loading lecture…</Text>}
          <VStack gap={6} paddingBlockStart={6}>
            <HStack hAlign="center">
              <Button
                variant={studied ? 'secondary' : 'primary'}
                label={studied ? 'Marked as studied (click to undo)' : 'Mark this lecture as studied'}
                icon={studied ? <CheckIcon className="ic" /> : undefined}
                onClick={() => toggle(lec.n)}
              />
            </HStack>
            <HStack hAlign="between" gap={3} wrap="wrap">
              {prev ? <Button label={`← Lecture ${prev.n}: ${prev.short}`} onClick={() => navigate(`/lecture/${prev.n}`)} /> : <span />}
              {next && next.built ? (
                <Button label={`Lecture ${next.n}: ${next.short} →`} onClick={() => navigate(`/lecture/${next.n}`)} />
              ) : next ? (
                <Button label={`Lecture ${next.n}: ${next.short} (coming soon)`} isDisabled />
              ) : (
                <span />
              )}
            </HStack>
          </VStack>
          </VStack>
        </article>
      </section>
    </section>
  );
}
