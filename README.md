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

## Publish it on GitHub Pages

1. Open the repository on GitHub → **Settings** → **Pages**.
2. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
3. Choose branch **main** and folder **/ (root)**, then **Save**.
4. After a minute the site is live at `https://<your-username>.github.io/<repo-name>/`.

No build step is needed on GitHub: the finished HTML is committed (a `.nojekyll` file
is included so GitHub serves the files exactly as they are).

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
