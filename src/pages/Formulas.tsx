import {useRef, useEffect, useState} from 'react';
import {Heading, Text} from '@astryxdesign/core/Text';
import {VStack} from '@astryxdesign/core/Stack';
import {hasFormulas, loadBody} from '../lib/content';
import {enhance} from '../lib/enhance';

export function FormulasPage() {
  const [html, setHtml] = useState<string | null>(null);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    loadBody('formulas')?.then(setHtml);
  }, []);
  useEffect(() => {
    if (html && ref.current) void enhance(ref.current, null);
  }, [html]);

  return (
    <section className="page">
      <VStack gap={6} paddingBlock={8}>
        <Heading level={1}>Formula sheet</Heading>
        {hasFormulas && html ? (
          <section className="prose" ref={ref} dangerouslySetInnerHTML={{__html: html}} />
        ) : (
          <Text type="supporting">The formula sheet is written after the last lecture. It will list every key formula grouped by lecture.</Text>
        )}
      </VStack>
    </section>
  );
}
