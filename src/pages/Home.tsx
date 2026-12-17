import {useNavigate} from 'react-router-dom';
import {ArrowRightIcon, CheckCircleIcon} from '@heroicons/react/24/outline';
import {Button} from '@astryxdesign/core/Button';
import {Divider} from '@astryxdesign/core/Divider';
import {Grid} from '@astryxdesign/core/Grid';
import {Item} from '@astryxdesign/core/Item';
import {HStack, VStack} from '@astryxdesign/core/Stack';
import {Heading, Text} from '@astryxdesign/core/Text';
import {lectures, site} from '../lib/content';
import {useStudied} from '../lib/progress';

const steps = [
  {t: 'Read the big picture first', d: 'Each lecture opens with why the topic exists and a one-line map of what follows.'},
  {t: 'Play with the simulations', d: 'Drag a slider before you read the formula. The intuition arrives first, the algebra second.'},
  {t: 'Work every example before the answer', d: 'Cover the solution, try it on paper, then open it. Numbers are checked by code.'},
  {t: 'Close with the quiz', d: 'Six questions per lecture, each with an explanation of why the wrong options are wrong.'},
];

const colours = [
  {c: 'var(--color-data-categorical-orange)', n: 'Voltage'},
  {c: 'var(--color-data-categorical-cyan)', n: 'Current'},
  {c: 'var(--color-data-categorical-pink)', n: 'Power'},
  {c: 'var(--color-data-categorical-green)', n: 'In phase / OK'},
  {c: 'var(--color-data-categorical-red)', n: 'Warning'},
  {c: 'var(--color-accent)', n: 'Key result'},
];

export function Home({mode}: {mode: 'dark' | 'light'}) {
  const navigate = useNavigate();
  const {studied, isStudied} = useStudied();
  const built = lectures.filter((l) => l.built);
  const first = built.find((l) => !isStudied(l.n)) ?? built[0];

  return (
    <section className="page">
      <VStack gap={10} paddingBlock={10}>
        <Grid columns={{minWidth: 360, repeat: 'fit'}} gap={8}>
        <VStack gap={5} hAlign="start">
          <Text type="label" color="accent">
            {site.course}
          </Text>
          <Heading level={1} type="display-1">
            AC circuits, explained one picture at a time.
          </Heading>
          <Text type="large" color="secondary" as="p">
            Eight lectures rebuilt as interactive notes: every idea gets a diagram, a simulation you can drag, and a worked example whose numbers are
            checked by code. Written for the {site.course} course.
          </Text>
          <HStack gap={3} wrap="wrap">
            <Button
              variant="primary"
              label={studied.length ? `Continue with Lecture ${first.n}` : 'Start with Lecture 1'}
              icon={<ArrowRightIcon className="ic" />}
              onClick={() => navigate(`/lecture/${first.n}`)}
            />
            <Button variant="secondary" label="See all lectures" onClick={() => document.getElementById('lectures')?.scrollIntoView({behavior: 'smooth'})} />
          </HStack>
        </VStack>
          <iframe
            key={mode}
            src={`/hairline-dynamo.html?theme=${mode}`}
            title="Interactive figure: a wire loop turning between two magnets. Move the pointer over it to turn the loop."
            className="hero-figure"
            loading="lazy"
          />
        </Grid>

        <VStack gap={3} id="lectures">
          <Heading level={2}>Lectures</Heading>
          <Divider />
          <VStack gap={0}>
            {lectures.map((l) => (
              <Item
                key={l.n}
                density="spacious"
                marker={<Text type="label" color={l.built ? 'accent' : 'secondary'}>{String(l.n).padStart(2, '0')}</Text>}
                label={l.title}
                description={l.built ? l.lede : `${l.topics.slice(0, 4).join(' · ')}. Coming soon.`}
                descriptionLines={2}
                isDisabled={!l.built}
                href={l.built ? `/lecture/${l.n}` : undefined}
                endContent={
                  l.built ? (
                    isStudied(l.n) ? (
                      <HStack gap={1} vAlign="center">
                        <CheckCircleIcon className="ic" style={{color: 'var(--color-success)'}} />
                        <Text type="supporting" size="sm">Studied</Text>
                      </HStack>
                    ) : (
                      <Text type="supporting" size="sm">{l.time}</Text>
                    )
                  ) : undefined
                }
              />
            ))}
          </VStack>
        </VStack>

        <VStack gap={3}>
          <Heading level={2}>How to use these notes</Heading>
          <Divider />
          <Grid columns={{minWidth: 256, repeat: 'fit'}} gap={6}>
            {steps.map((s, i) => (
              <VStack key={s.t} gap={1}>
                <Text type="label" color="accent">Step {i + 1}</Text>
                <Text weight="semibold">{s.t}</Text>
                <Text type="supporting" size="sm">{s.d}</Text>
              </VStack>
            ))}
          </Grid>
        </VStack>

        <VStack gap={3}>
          <Heading level={2}>Colour code used in every diagram</Heading>
          <Divider />
          <HStack gap={6} wrap="wrap">
            {colours.map((c) => (
              <HStack key={c.n} gap={2} vAlign="center">
                <i className="swatch" style={{background: c.c}} />
                <Text size="sm">{c.n}</Text>
              </HStack>
            ))}
          </HStack>
        </VStack>
      </VStack>
    </section>
  );
}
