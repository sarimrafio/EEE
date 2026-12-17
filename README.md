# AC Circuits Studio — PHY-2101 visual study notes

Interactive, visual notes for **PHY-2101 · Fundamentals of Electronic Engineering**
(AC fundamentals, phasors, impedance and power, network theorems, transformers,
resonance, filters and three-phase systems).

Every lecture page has plain-English explanations, circuit diagrams, phasor diagrams,
interactive simulations you can drag sliders on, fully worked examples and a short quiz.

> Unofficial study notes made for learning. Not affiliated with the university, the
> instructor or any textbook publisher. All diagrams and examples are original work
> (examples are the same *type* as the course examples, with different numbers).
> Always cross-check with your own lecture slides and textbook.

## Run it

```
npm ci
npm run dev        # http://localhost:5173
npm run build      # type-check + production build into dist/
```

Built with React 19, Vite, TypeScript and the [Astryx](https://astryx.design) design system
(app shell, navigation, outline, buttons, theme). The home-page figure is an isometric
[Hairline](https://github.com/lucasmarkes/hairline) drawing (`public/hairline-dynamo.html`).

## Deploy

* **Vercel**: import the repo (or run `vercel --prod`). `vercel.json` sets the Vite preset, `dist` output and SPA rewrites.
* **Render**: New → Blueprint, pick this repo. `render.yaml` creates a static site (`npm ci && npm run build`, publish `dist`, rewrite `/*` to `/index.html`).

## Where things are

* `content/lecture-N.html`: lecture text (KaTeX maths between `$...$`) with `{{fig:name|caption}}` placeholders
* `tools/figs_lN.py`: diagrams for lecture N, drawn as SVG by `tools/svglib.py`
* `public/assets/js/lecN.js`: interactive simulations for lecture N
* `src/styles/content.css`: lecture-body styles, all colours from Astryx tokens
* `src/themes/acs/acsTheme.ts`: the gold accent theme

After editing `content/` or `tools/figs_*.py`, regenerate the page bodies (Python 3, no packages) and commit `src/generated/`:

```
npm run content
```

## Progress

Lectures are added as they are finished; unfinished ones show as "coming soon" on the home page.
