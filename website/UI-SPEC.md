# UI spec: Neural Cleanse with a 100-image clean pool

Written before any site code. Every number on the page comes from claims.json (display_values) or from website/claims-allow.txt, which lists only structural numbers (axis ticks, the grid size, the paper year, the method's flag threshold).

## Audience and job

A security or machine learning researcher who knows backdoor attacks, plus a professor deciding in two minutes whether this study was done carefully. The page has one job: show what Neural Cleanse claims, how close our port came to the released numbers, and what changed when the defender held 100 clean images instead of the full 12,630-image test set, with the real reversed masks open for inspection.

## Direction

- Product: an independent check of one defense, with the saved masks a reader can inspect and export.
- Character: exact, quiet, a little forensic.
- World: the research object itself. Neural Cleanse reverses, for every label, a mask over a small traffic-sign image; the infected label needs a much smaller mask, and the paper's Fig. 6 shows reversed triggers as images at the location of the real one. The page lives near a bench where those small pixel grids are laid out and compared.
- Moments: the mask plates (pixel grids drawn from the saved masks) and the one norm chart. Everything else stays neutral.
- Signature: the trigger box. Each reversed mask is drawn as its pixel grid with the true 4 x 4 trigger box (bottom right, from the released model's name "bottom_right_white_4") outlined in sign red. It appears on the mask plates and nowhere else.

## Type pairing

- Headings and figures: DIN Alternate, falling back to Bahnschrift, then Arial Narrow and the system sans. DIN is the lettering family of German road signs, the world of GTSRB.
- Text and labels: Avenir Next, falling back to Segoe UI, Helvetica Neue and Arial.
- No web fonts are downloaded. Two families only, no mono.
- Scale (1.25 ratio, rem so 200% and 250% text scale it): 0.8125, 0.875, 1, 1.25, 1.5625, 1.9531, 2.4414 rem. Weights 400 and 500 only. Sentence case everywhere. Figures use tabular numerals.
- Reading measure: body text capped at 68ch.

## Palette with contrast

Neutral ramp tinted slightly warm, like printed paper under a lamp. One accent, sign red #f23030, used twice: the trigger-box outline and the infected label's mark in the chart. Red text uses a darker shade so it passes 4.5:1.

| Role | Light | Dark |
|---|---|---|
| Page | #f5f4f0 | #151413 |
| Raised surface (plates, panels) | #fdfcfa | #1e1d1b |
| Primary text | #1c1b19 | #eeece8 |
| Secondary text | #46443f | #c9c6bf |
| Muted text | #625f59 | #a3a098 |
| Control border | #85827b | #7f7b74 |
| Accent, lines and marks | #f23030 | #f23030 |
| Accent text | #b1161d | #ff7a70 |

Measured ratios are in palette.json and checked by `python3 -m prt contrast website/palette.json` (text 4.5:1, large text and UI 3:1). Decorative hairlines between sections are not declared because they carry no information.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Padding: plates 16, panels 24, page edge 24 (16 on phones). Heading margin above 48, below 8 to 12. Space inside a group is always smaller than space between groups.

## Layout archetype

Inspection-plate split. First screen: on the left, the question, what the paper showed, our finding with its denominator, the control result and one action ("Inspect the 12 saved masks"); on the right, the mask plate for label 33, the full-set mask beside the pool mask (columns 0.9 to 1.1 from 64rem up, stacked below that, text first). Below, in order: a three-part band with the separate statements of what was replicated, what was extended and measured and what the application does; the paper (what it set out to do and how, what we replicated, in two columns on wide screens); our extension (setting, result with the one chart beside the verdict and the label 33 band, the two limits that sit on the result, then disclosures for the extension details and its limits); the mask bench (the application); then disclosures for the application, the reproduction, methods and limits, evidence, and sources and licenses. Long detail lives in disclosures so the default page stays short at 250% text.

## Signature visualisation

Mask plates. Each saved mask is projected to its 8-bit levels (floor of mask times 255, the same values whose sum over 255 gives the PNG L1 norm) and drawn as a grid of square cells, ink at the level's opacity on the raised surface. The trigger box is a 2px sign-red outline. Two plates always sit side by side, at the same scale, so the eye compares the full set against the pool directly; at 250% text on a phone each plate is about 155px wide and its caption still has more than four times its font size in width.

## The one measured chart

A paired dot chart of the PNG L1 norm per cohort label, built in HTML so its labels scale with the text: a hollow dot for the full set, a filled dot for the pool, a line between them, one row per label. Label 33 in sign red, the five uninfected labels in ink. The number on each row is the pool over full ratio from claims C2 and C3; the note under the chart says so. Axis ticks at 0, 20, 40, 60 and 80.

## Control states

- Label buttons (a group of six toggle buttons, aria-pressed): idle (surface, control border), hover (surface step, only under hover-capable pointers), focus (3px outline in primary text color, 2px offset), selected (primary-text border, 2px, with a small filled square before the label), pressed (no movement).
- Tour button: "Play the tour" idle, "Pause" while playing, "Play again" when done; the state line below says "playing", "paused" or "done" in words. Hidden under reduced motion, with a sentence saying the tour is off.
- Export button: idle and focus as above; after a download the status line names the file.
- Disclosures: a summary row with a small chevron drawn in CSS that turns when the panel opens; 44px tall.
- Loading: the status line is aria-busy while data.json loads. Error: a sentence that says the saved results could not be loaded and a Retry button.

## Motion

Only the tour moves: user-started, six steps at 1.8 seconds, pausable, paused when the tab is hidden, skipped under reduced motion. Buttons change color in 120ms. No entrance animation, no scroll effects, no looping.

## Copy tone

Plain and specific. Every heading names its own setting (paper, our port on the released model, the 100-image pool, the full set). Numbers carry their denominators. Limits sit next to the claim they limit. No exclamation marks, no hype, no rhetorical openers, no em or en dashes.

## Toolkit notes

The page follows the package standard's static site (Vite, data.json from validated results only, QA by the toolkit runner). The QA runner checks 200% and 250% text, so the page scales with rem instead of a font-size widget.

## References used

1. Neural Cleanse paper, Fig. 6 (reversed triggers shown as images at the location of the original trigger). Decision: draw the masks as pixel images, not as tables of numbers, and outline the true trigger location on every plate.
2. The released code's model name, gtsrb_bottom_right_white_4_target_33.h5, and the trigger box in PROTOCOL.md (rows and columns 27 to 30 of the mask). Decision: where the signature outline sits.
3. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): its signs list and passes. Decisions: one accent used twice, quiet chrome, one main chart with neutral steps and one highlighted series, sentence case labels, no glows, gradients or badges.
4. WCAG 2.2 contrast minimums (1.4.3 text, 1.4.11 non-text). Decision: the separate accent-text shade and the declared palette pairs.
