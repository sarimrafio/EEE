import meta from '../generated/meta.json';

export interface Lecture {
  n: number;
  slug: string;
  title: string;
  short: string;
  lede: string;
  topics: string[];
  goals: string[];
  reading: string[];
  time: string;
  built: boolean;
}

export const site = meta.site;
export const lectures = meta.lectures as Lecture[];
export const hasFormulas = meta.hasFormulas;
export const hasQbank = (meta as {hasQbank?: boolean}).hasQbank === true;

/** Lazy loaders for the generated page bodies (one chunk per lecture). */
const bodies = import.meta.glob('../generated/*.html', {query: '?raw', import: 'default'}) as Record<
  string,
  () => Promise<string>
>;

export function loadBody(slug: string): Promise<string> | null {
  const load = bodies[`../generated/${slug}.html`];
  return load ? load() : null;
}

export interface Heading {
  id: string;
  label: string;
  level: 1;
}

/** Section headings of a page body, for the outline. */
export function headingsOf(html: string): Heading[] {
  const re = /<section class="sec" id="([^"]+)">\s*<h2>(?:<span class="n">([^<]*)<\/span>)?([\s\S]*?)<\/h2>/g;
  const out: Heading[] = [];
  let m: RegExpExecArray | null;
  while ((m = re.exec(html))) {
    const title = m[3].replace(/<[^>]+>/g, '').trim();
    out.push({id: m[1], label: m[2] ? `${m[2]}. ${title}` : title, level: 1});
  }
  return out;
}
