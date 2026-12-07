# Unslop review

Method: the signs list and checklist of Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the QA screenshots. Three images were opened, the limit for this stage: `qa/screenshots/desktop-home.png` from QA run 2, `qa/screenshots/tablet-text-200.png` from QA run 4 (the full page, too small to read at display scale, so used only for layout), and one image of crops from `phone-text-250.png` and `tablet-text-200.png` from QA run 5 (`qa/review/enlarged-text-crops.png`: first screen and evidence sheet at 250 percent and 200 percent). Fixes made after that image were checked by the QA runner's overflow, narrow-column, axe and Lighthouse checks and by measuring the page, not by opening another screenshot.

## Direction

- Product: a study page that measures LOF's tail noise on boundary-free uniform data as dimension grows, with a bench for the 9 saved seeds.
- Character: exact, patient, a little handmade.
- World: a dressmaker's paper pattern, tissue-tan sheet, black print, carbon-blue tracing marks.
- Moments: the two pattern pieces of the saved example and the one measured chart.
- Signature: edge notches, matching notches on opposite edges for the torus (edges join) and a heavy cut line for the cube (border kept).

## Signs found and fixed

| Where | Sign or defect | Fix |
|---|---|---|
| First screen, right column | The error note and Retry showed next to the loaded example, because `display: grid` overrode the `hidden` attribute | `[hidden] { display: none !important; }`; the note now shows only when loading fails |
| First screen | "Saved results loaded" sat above the example card like debug text | moved under the example as one quiet line |
| Chart legend | The two geometry glyphs stretched to 361 px, because the chart rule `svg { width: 100% }` also hit the icons (icons in many sizes) | rule scoped to `#chart svg`; every glyph is 20 px |
| Chart | 9 dots per dimension overlapped into blobs and the faded cube dots read as smudges | dots spread 3 units apart, torus and cube columns 56 units apart, the selected geometry's median drawn in ink |
| Disclosures | Summaries lost their open marker (`display: flex`), so nothing said they open | a plus or minus mark in accent ink before each summary |
| Evidence sheet at 200 percent text | The label column of the facts took the full width and squeezed the values to nothing | label stacked over value at every width |
| Whole page at 250 percent text | 29,407 px tall, so the full-page screenshot repeated after 16,384 px | copy tightened, checks and untested scope moved into their disclosures; now 15,439 px at 250 percent on a phone and 8,330 px at 200 percent on a tablet |
| Heading at 250 percent text | The h1 at 2.44rem left a column narrower than four characters of its own size | `clamp(1.75rem, 1rem + 4vw, 2.44rem)` |
| Body text on wide screens | Automatic hyphenation broke words such as reachability at desktop width | hyphenation kept only below 60rem, where it stops long words overflowing |

## Checklist

- One tinted neutral ramp (tissue paper), three text roles, one accent (#1279a8, with #0b5a80 as its text shade); all 34 declared pairs pass `prt contrast`.
- No gradients, glows, coloured shadows, blobs or emoji; the only icons are the two notch glyphs at one size and stroke.
- Bodoni 72 headings at weight 400, Seravek text at 400 and 500, Andale Mono figures with tabular digits; sentence case, no tracked uppercase, no italic.
- One primary action on the first screen (Inspect one seed); one chart; motion only in the visitor-started, finite step-through, hidden under reduced motion.
- Template check: the notch glyphs and pattern pieces say torus against cube, which is this study's variable; swapping in another product's name would leave a page about borders and MinPts.

## Left as is

- The chart keeps a fixed log scale from 0.01 to 2 so the step-through does not rescale between MinPts values; at MinPts 10 the band above 0.3 is empty.
- Mono values in the evidence sheet wrap mid-line at 250 percent text on a phone; they stay readable and inside the column.
