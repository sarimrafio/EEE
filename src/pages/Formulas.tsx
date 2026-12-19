import {useEffect, useMemo, useRef, useState} from 'react';
import {Outline} from '@astryxdesign/core/Outline';
import {Heading, Text} from '@astryxdesign/core/Text';
import {VStack} from '@astryxdesign/core/Stack';
import {hasFormulas, headingsOf, loadBody} from '../lib/content';
import {enhance} from '../lib/enhance';

import {attachFit} from '../lib/fit';

export function FormulasPage() {
  const [html, setHtml] = useState<string | null>(null);
  const ref = useRef<HTMLElement>(null);

  useEffect(() => {
    void loadBody('formulas')?.then(setHtml);
  }, []);
  useEffect(() => {
    if (html && ref.current) void enhance(ref.current, null);
  }, [html]);

  useEffect(() => (html && ref.current ? attachFit(ref.current) : undefined), [html]);

  const headings = useMemo(() => (html ? headingsOf(html) : []), [html]);

  return (
    <section className="page">
      <section className="lec-layout">
        <aside className="lec-rail">{headings.length > 0 && <Outline items={headings} offset={72} label="On this page" />}</aside>
        <article className="lec-main">
          <VStack gap={6}>
            <VStack gap={3}>
              <Text type="label" color="accent">
                Revision
              </Text>
              <Heading level={1}>Formula sheet</Heading>
              <Text type="large" color="secondary" as="p">
                Every key formula of Lectures 1 to 8 in one place, with a note on when to use it.
              </Text>
            </VStack>
            {hasFormulas && html ? (
              <section className="prose" ref={ref} dangerouslySetInnerHTML={{__html: html}} />
            ) : (
              <Text type="supporting">{hasFormulas ? 'Loading the formula sheet…' : 'The formula sheet is not published yet.'}</Text>
            )}
          </VStack>
        </article>
      </section>
    </section>
  );
}
