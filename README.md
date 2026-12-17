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

## Deploy on Vercel

This is a plain static site, so there is **no build step**.

1. On [vercel.com](https://vercel.com) choose **Add New → Project** and import this GitHub repository.
2. Leave **Framework Preset** as **Other**. Leave Build Command and Install Command empty.
   Leave **Output Directory** as the project root (the included `vercel.json` already sets this).
3. Press **Deploy**. Every later `git push` to `main` redeploys automatically.

(It also works on any other static host, for example GitHub Pages: Settings → Pages →
Deploy from a branch → `main` / root.)

## Open it on your computer

Open `index.html` in any browser. Everything (including the maths font) is bundled, so
it also works offline.

## Rebuild after editing

The pages are generated from `src/` by a small Python script (Python 3, no packages needed):

```
python3 tools/build.py
```

* `src/*.html` — lecture text (KaTeX maths between `$...$`)
* `tools/figs_lN.py` — the diagrams for lecture N, drawn as SVG by `tools/svglib.py`
* `assets/js/lecN.js` — the interactive simulations for lecture N
* `assets/css/style.css` — the black-and-gold theme (light theme via the ☀ button)

## Progress

Lectures are added as they are finished; unfinished ones show as "coming soon" on the home page.
