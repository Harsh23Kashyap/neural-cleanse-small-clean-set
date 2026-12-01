# Unslop review

Method: the signs list and passes of unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), applied to the QA screenshots of the first full QA run. Three images were opened, each a composite cut from those screenshots (qa/review/): desktop-home.png (the first screen and the extension section side by side), tablet-text-200.png (four bands) and phone-text-250.png (six bands). The rerun's screenshots were not opened; the rerun's automated checks cover them.

Direction (from UI-SPEC.md): an independent check of one defense; exact, quiet, a little forensic; the world is the small traffic-sign mask grid; the moments are the mask plates and the norm chart; the signature is the sign-red trigger box on every plate.

## Signs found and fixed

| Where | Sign | Fix |
|---|---|---|
| Body text at 1440 px and at 200% on a tablet | Automatic hyphenation split words ("trig-ger", "in-dex", "re-versed-trigger") | Hyphenation off from 48rem up; kept on phones, where it helps long words at 250% text |
| Scope list at 200% text; bench evidence at 200% text (QA failure) | Label column took most of the width and squeezed the values ("11.769 full set, 11.204 pool", "C3, C5, C7, C9") | Each label and value is a wrapping row: side by side when there is room, value under the label when there is not |
| Paper and extension sections at 1440 px | One 68ch column with the right half of the screen empty | Two-column grids on wide screens (aims and method beside the replication table; chart beside the verdict, the label 33 band and the limits); the three scope statements as one band |
| First screen at 1440 px | Plates small beside a long text column | Plate column takes 1.1 of 2 shares from 64rem up (each plate 281 px wide, was about 250) |
| Plates at 200% and 250% text | Stacked one per row, each mostly empty space | The two plates always sit side by side at the same scale |
| Status line and chart summary (QA failure) | Hidden helper text measured as a 1 px column | Status text shortened to "Loaded"; the chart summary is now visible in the chart note |
| Whole page at 250% text on a phone | 41,612 px tall by default | Extension details and its limits moved into disclosures beside the result; 25,977 px now, 12,074 px at 200% on a tablet |
| Chart rows | "pool over full" repeated on all 6 rows | The ratio alone on each row, explained once in the note under the chart |

## Signs checked and not present

- No hue gradients, gradient text, glows, colored shadows, blobs or neon borders. The only repeating line pattern is the 1 px pixel grid inside each mask plate.
- One accent, sign red #f23030, used for the trigger box and for label 33 in the chart; red text uses #b1161d (light) and #ff7a70 (dark).
- No emoji and no icon set. The only marks are the chart dots, the square before the selected label and the disclosure chevron, all drawn in CSS.
- Headings at weight 500, sentence case everywhere, no uppercase tracked labels, no italic, tabular figures in the table, chart and evidence.
- One primary action on the first screen and one on the bench (export); no badges, pills, avatars, star rows or testimonials.
- No exclamation marks or hype words. Motion is only the user-started tour and 120 ms color changes.
- Template check: swapping the product name would not fit another product; the mask plates with the trigger box and the paired norm chart belong to this study only.

## Kept, with reasons

- qa/screenshots/phone-text-250.png is taller than the 16,384 px a single Chrome capture holds, so its lower part repeats the upper part. qa/bands/ holds 8 viewport captures of the same page at 250% text that cover all 25,977 px. They were made after the review and were not opened here.
- DIN Alternate and Avenir Next are Apple system fonts. Other systems fall back to Bahnschrift and Segoe UI, then Arial; this was not checked on Windows or Linux.
- Dark mode was checked by axe in both QA runs (no violations) and by the declared palette contrast, not by eye after the fixes.
- Each mask plate shows the stored 8-bit levels at their opacity. Most cells of the label 33 masks are empty, which is the finding (a small trigger in the corner), so the plates were not cropped or rescaled.
