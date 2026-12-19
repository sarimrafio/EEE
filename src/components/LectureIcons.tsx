import type {ReactElement, SVGProps} from 'react';

/* Eight small illustrations, one per lecture, drawn on a 32 x 32 grid. Colours come from the theme's data palette. */
const C = {
  orange: 'var(--color-data-categorical-orange)',
  cyan: 'var(--color-data-categorical-cyan)',
  green: 'var(--color-data-categorical-green)',
  pink: 'var(--color-data-categorical-pink)',
  purple: 'var(--color-data-categorical-purple)',
  red: 'var(--color-data-categorical-red)',
  gold: 'var(--color-accent)',
  ink: 'currentColor',
};

/** a curve sampled into a polyline */
function curve(f: (x: number) => number, x0: number, x1: number, n: number): string {
  const pts: string[] = [];
  for (let k = 0; k <= n; k++) {
    const x = x0 + ((x1 - x0) * k) / n;
    pts.push(`${x.toFixed(1)} ${f(x).toFixed(1)}`);
  }
  return `M${pts.join(' L')}`;
}

const sine = (shift: number) => curve((x) => 16 - 8.5 * Math.sin(((x - 3) / 26) * 2 * Math.PI * 1.25 - shift), 3, 29, 52);
const damped = curve((x) => 16 - 11 * Math.exp(-0.11 * (x - 3)) * Math.cos(0.85 * (x - 3)), 3, 29, 60);
const envUp = curve((x) => 16 - 11 * Math.exp(-0.11 * (x - 3)), 3, 29, 12);
const envDown = curve((x) => 16 + 11 * Math.exp(-0.11 * (x - 3)), 3, 29, 12);
const phase = sine(0);

function Svg({children, ...rest}: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 32 32" fill="none" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" {...rest}>
      {children}
    </svg>
  );
}

/** 1. AC fundamentals: a rotating phasor and the sine wave it draws */
function Fundamentals(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <circle cx="9" cy="9" r="6" stroke={C.cyan} fill={C.cyan} fillOpacity="0.15" />
      <path d="M9 9 L13.2 4.8" stroke={C.gold} />
      <circle cx="13.2" cy="4.8" r="1.4" fill={C.gold} stroke="none" />
      <path d="M13.2 4.8 H29" stroke={C.pink} strokeDasharray="1.5 2.5" strokeWidth="1.8" />
      <path d="M3 23 H29" stroke={C.ink} strokeOpacity="0.35" strokeWidth="1.6" />
      <path d="M3 23 C6 15 10 15 16 23 C22 31 26 31 29 23" stroke={C.orange} strokeWidth="2.5" />
    </Svg>
  );
}

/** 2. AC circuits: a loop with a resistor, an inductor and a capacitor */
function Circuits(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M4 9 H7 L8.5 5 L10.5 13 L12.5 5 L14.5 13 L15.5 9" stroke={C.orange} strokeWidth="2.3" />
      <path d="M15.5 9 a2 2 0 0 1 4 0 a2 2 0 0 1 4 0 a2 2 0 0 1 4 0 H29" stroke={C.cyan} strokeWidth="2.3" />
      <path d="M4 9 V23 H14 M17 23 H29 V9" stroke={C.ink} strokeOpacity="0.7" />
      <path d="M14 18 V28 M17 18 V28" stroke={C.green} strokeWidth="2.3" />
      <circle cx="4" cy="16" r="2" fill={C.gold} stroke="none" />
    </Svg>
  );
}

/** 3. Methods of analysis: a mesh of nodes with one loop highlighted */
function Methods(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M6 6 H26 V26 H6 Z M6 6 L16 16 L26 26 M26 6 L16 16 L6 26" stroke={C.ink} strokeOpacity="0.55" strokeWidth="1.8" />
      <path d="M6 6 H26 L16 16 Z" stroke={C.pink} fill={C.pink} fillOpacity="0.22" strokeWidth="1.8" />
      <circle cx="6" cy="6" r="2.6" fill={C.purple} stroke="none" />
      <circle cx="26" cy="6" r="2.6" fill={C.orange} stroke="none" />
      <circle cx="16" cy="16" r="3" fill={C.gold} stroke="none" />
      <circle cx="6" cy="26" r="2.6" fill={C.green} stroke="none" />
      <circle cx="26" cy="26" r="2.6" fill={C.cyan} stroke="none" />
    </Svg>
  );
}

/** 4. Network theorems: any network replaced by a source and one impedance (Thevenin) */
function Theorems(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <rect x="2.5" y="8" width="10" height="16" rx="2.5" stroke={C.purple} fill={C.purple} fillOpacity="0.2" />
      <path d="M12.5 12 H15 M12.5 20 H15" stroke={C.ink} strokeOpacity="0.7" />
      <path d="M17 14.5 H21 M17 18.5 H21" stroke={C.pink} strokeWidth="2.5" transform="translate(-2.5 -1)" />
      <circle cx="26" cy="9.5" r="3.6" stroke={C.orange} fill={C.orange} fillOpacity="0.2" />
      <path d="M24.2 9.5 q0.9 -1.8 1.8 0 t1.8 0" stroke={C.orange} strokeWidth="1.6" />
      <path d="M26 13.1 V15 L24 16.5 L28 19 L24 21.5 L28 24 L26 25.5 V28" stroke={C.cyan} strokeWidth="1.9" />
      <path d="M26 5.9 V3.5 M26 28 V30" stroke={C.ink} strokeOpacity="0.7" />
    </Svg>
  );
}

/** 5. Transformers: two windings on a shared core */
function Transformers(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M9 3 V6 a2.5 2.5 0 0 0 0 5 a2.5 2.5 0 0 0 0 5 a2.5 2.5 0 0 0 0 5 a2.5 2.5 0 0 0 0 5 V29" stroke={C.orange} strokeWidth="2.3" />
      <path d="M23 3 V6 a2.5 2.5 0 0 1 0 5 a2.5 2.5 0 0 1 0 5 a2.5 2.5 0 0 1 0 5 a2.5 2.5 0 0 1 0 5 V29" stroke={C.cyan} strokeWidth="2.3" />
      <path d="M14.5 5 V27 M17.5 5 V27" stroke={C.gold} strokeWidth="2.5" />
      <path d="M14.8 16 H17.2" stroke={C.green} strokeWidth="1.8" />
      <path d="M3 3 H9 M23 3 H29" stroke={C.ink} strokeOpacity="0.6" strokeWidth="1.8" />
    </Svg>
  );
}

/** 6. Damping and resonance: a decaying oscillation inside its envelope */
function Damping(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M3 16 H29" stroke={C.ink} strokeOpacity="0.35" strokeWidth="1.6" />
      <path d={envUp} stroke={C.purple} strokeWidth="1.7" strokeDasharray="2 2.2" />
      <path d={envDown} stroke={C.purple} strokeWidth="1.7" strokeDasharray="2 2.2" />
      <path d={damped} stroke={C.pink} strokeWidth="2.5" />
      <circle cx="3" cy="5" r="1.8" fill={C.pink} stroke="none" />
    </Svg>
  );
}

/** 7. Filters and Bode plots: a low-pass magnitude curve with its corner frequency */
function Filters(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M4 3 V28 H30" stroke={C.ink} strokeOpacity="0.55" strokeWidth="1.8" />
      <path d="M5 9 H14 L29 25" stroke={C.orange} strokeWidth="1.8" strokeDasharray="2 2.2" />
      <path d="M14 9 V28" stroke={C.cyan} strokeWidth="1.7" strokeDasharray="2 2.2" />
      <path d="M5 9 H11 C15 9 17 12 19.5 15.5 C22 19 25 22.5 29 25" stroke={C.green} strokeWidth="2.3" />
      <circle cx="14" cy="11.4" r="2" fill={C.pink} stroke="none" />
    </Svg>
  );
}

/** 8. Polyphase: three sine waves, 120 degrees apart */
function Polyphase(p: SVGProps<SVGSVGElement>) {
  return (
    <Svg {...p}>
      <path d="M3 16 H29" stroke={C.ink} strokeOpacity="0.35" strokeWidth="1.6" />
      <path d={phase} stroke={C.orange} strokeWidth="2.3" />
      <path d={sine((2 * Math.PI) / 3)} stroke={C.green} strokeWidth="2.3" />
      <path d={sine((4 * Math.PI) / 3)} stroke={C.cyan} strokeWidth="2.3" />
    </Svg>
  );
}

const icons: Record<number, (p: SVGProps<SVGSVGElement>) => ReactElement> = {
  1: Fundamentals,
  2: Circuits,
  3: Methods,
  4: Theorems,
  5: Transformers,
  6: Damping,
  7: Filters,
  8: Polyphase,
};

export function LectureIcon({n, className}: {n: number; className?: string}) {
  const Icon = icons[n] ?? Fundamentals;
  return <Icon className={className} />;
}
