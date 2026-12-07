# UI spec: LOF's MinPts guideline in 2, 4 and 8 dimensions

Written before the markup. Every figure on the page comes from claims.json (static copy) or from data.json, which build/project_data.py writes from the validated raw files behind claims C1 to C3, C8 and C10; build/check_projection.py compares every projected field back.

## Audience and job

A database or data mining researcher who knows LOF, and a newcomer who does not. In one screen they should learn the question (does the MinPts 10 guideline, set from 2-d examples, get noisier in 8 dimensions), the answer with its denominator (9 samples of 2,000 points per dimension) and the control. Then they pick one real seed, read its evidence, compare it with another seed and download a case file that a bundled checker accepts.

## Direction

- Product: a study page that measures LOF's tail noise on boundary-free uniform data as dimension grows, with a bench for the 9 saved seeds.
- Character: exact, patient, a little handmade.
- World: a dressmaker's paper pattern. Tissue-tan sheet, black print, carbon-blue tracing marks, notches that tell which edges join.
- Moments: the saved example (two pattern pieces) and the one measured chart.
- Signature: edge notches. A torus sample is a pattern piece whose opposite edges carry matching notches (single on top and bottom, double on left and right), because those edges join and no point sits on a border. A cube sample is the same piece with a heavy cut line, because its border stays. The glyph is the geometry key in the switch, the chart legend and the example, and nowhere else.

## Type pairing

System stacks, nothing downloaded.

- Headings: Bodoni 72, weight 400, sizes 2.44rem, 1.56rem, 1.25rem (1.25 scale). Fallback Didot, then Georgia, then serif.
- Text, labels and controls: Seravek 1rem/1.55, weight 400 and 500. Fallback Avenir Next, then system-ui.
- Figures and seed ids: Andale Mono with tabular digits. Fallback Menlo, then ui-monospace.
- Sentence case everywhere, no tracked uppercase labels, no italic for emphasis.

## Palette with contrast

Measured by `python3 -m prt contrast website/palette.json` (all 34 pairs pass).

| Role | Light | Dark | Contrast on page (light / dark) |
|---|---|---|---|
| Page (tissue) | #f3eee3 | #1c1b18 | |
| Piece surface | #fbf8f2 | #25231f | |
| Text | #23211c | #ede7da | 13.9 / 13.98 |
| Secondary text | #4a463e | #cfc7b6 | 8.11 / 10.25 |
| Muted text | #615c52 | #aaa291 | 5.74 / 6.8 |
| Accent ink, links and selection | #0b5a80 | #8cc9e8 | 6.51 / 9.54 |
| Accent marks, torus series | #1279a8 | #58b0dd | 4.2 / 7.11 (ui) |
| Cube series, graphite | #57534b | #b8b0a0 | 6.61 / 8.0 (ui) |
| Control borders | #7a7469 | #8a8476 | 4.01 / 4.63 (ui) |

Selected buttons are accent ink with white text (7.53) in light and with #13202a text (9.18) in dark. The accent is #1279a8, claimed in the design registry before any markup.

## Spacing

4px grid: 4, 8, 12, 16, 24, 32, 48, 64. Controls at least 44px tall. Space inside a group is smaller than space between groups (12 inside the evidence sheet, 48 between sections). Page edge 24 on phones, 32 on wider screens; text measure capped at 68ch.

## Layout archetype

Paper pattern sheet split.

1. First screen: question, the paper's guideline, our finding with its denominator, the control and one action on the left; on the right one saved seed (seed 1000) as two pattern pieces, the 2-d and the 8-d torus sample at MinPts 10, each filled to its tail excess on one shared scale.
2. The paper half beside our half, each claim under a heading that names its own setting (Figure 8 clusters, Figure 7 cluster, torus at MinPts 10, torus at d = 4, unit cube with the border kept, checks, not tested).
3. Seed bench (the one application view): seed list, geometry switch, MinPts picker with a step-through, compare picker, evidence sheet, export, around one chart.
4. Closed disclosures: using the bench, the extension's method, the reproduction, limits, evidence files, sources and licenses.

Everything stacks in reading order below 48rem; label and value facts use `.pair-list`, card rows use `.stack-grid`.

## Signature visualisation and the one chart

The chart is the excess E (the amount by which the LOF value that only the top 1 percent of points exceed sits above 1) against dimension 2, 4 and 8 on a log scale, at the MinPts the visitor picks. Each of the 9 seeds is a dot per dimension; torus dots in accent marks, cube dots in graphite, the median as a short rule. The chosen seed is joined by a solid line, the compare seed by a dashed one. A dotted line falls as 1/d from the 2-d torus median, the rate the mechanism predicts. Axis labels are mono and muted, the grid is a hairline. The legend uses the edge-notch glyphs.

## Control states

Seed and geometry buttons are toggle buttons (`aria-pressed`): rest is a surface with a control border, hover a one-step darker surface, selected is accent ink with light text, focus a 3px accent-ink ring offset 2px. The MinPts and compare pickers are native selects. Play is disabled while the step-through runs to its end and the state line reads playing, paused or finished. Export is the primary button style. Disabled controls keep their border at full contrast and drop the fill.

## Motion

Only the step-through moves: it is started by the visitor, walks the 12 MinPts values once at 700 ms a step, can be paused, stops on a hidden tab and is replaced by the static MinPts picker under reduced motion (the Play button is hidden). Hovers change colour only. No entrance animation.

## Copy tone

Plain and specific. Numbers keep their denominators (9 seeds per dimension, 2,000 points per sample). Headlines and labels carry no trailing periods and no exclamation marks. Differences from the paper are written as differences in setup (counting convention, unstated cluster size), next to the claim they limit.

## References used and the decision each informed

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), its signs list: one accent used for one meaning, sentence case, weights 400 and 500, a muted mono chart grid and no glow; credited in THIRD_PARTY_NOTICES.md.
2. The /ui skill's type and spacing scales: the 1.25 heading scale and the 4px spacing steps above.
3. The flat-torus gluing diagram from topology teaching (a square whose opposite edges carry matching marks): the edge-notch glyph, so the reader sees which samples have no border.
4. Dressmaker's paper patterns (notches that must meet, cut lines): the tissue palette, the heavy cut line for the cube and the pattern-piece example.
5. Figures 7 and 8 of the paper, which plot LOF against MinPts: MinPts is the variable the visitor steps through, so the bench reads in the paper's own terms.
