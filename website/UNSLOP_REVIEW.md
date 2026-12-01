# Unslop review

Signs list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e (references/signs.md). Screenshots opened as images: 3 of 3 allowed (qa/screenshots/desktop-home.png top 2600 px, tablet-text-200.png middle, phone-text-250.png middle), from the first passing QA run.

## Signs found and fixed

- Type, mixed formats: legend lines in Andale Mono broke counts across lines with automatic hyphens ("in-side"). Fixed: `hyphens: none` on numbers, table cells, buttons and selects.
- Type, too many faces in one control row: "Step through all seeds" and "Pause" were set in the mono face like the seed ids. Fixed: those two buttons use the Verdana label face; only seed ids stay mono.
- Spacing, big empty gap: the resize-rule drawing reserved a third empty row under the two arms (viewBox 152 high for 104 of marks). Fixed: viewBox height 114.
- Copy, stray status: "Saved results loaded" sat as a body-size line between the first screen and the halves. Fixed: set in the small muted label face. Hiding it visually failed the narrow-column check at 200% and 250% text, so it stays visible.

## Signs checked and not present

- Surfaces and colour: no gradients, glows, blobs or glass; one neutral paper ramp; magenta appears on the finding value, the selected seed, the export button and the adaptive marks only.
- Type: headings at weight 500, sentence-case labels, no wide tracking, no italics for emphasis, tabular figures for counts.
- Icons: none used.
- Copy: no greetings, exclamation marks or hype words; every count has its denominator or its setting.
- Components: one chart, two series (grey control, magenta adaptive), muted grid, no pills or badges.
- Landing: no badge above the headline, one primary action on the first screen ("Inspect a seed on the bench").
- Motion: only the user-started seed walk-through; hidden under reduced motion; no hover scale.
- Template look: the page carries this study's own object (the resize window drawn to scale), not a generic hero.

## Enlarged text

Tablet at 200% and phone at 250% read cleanly in the opened screenshots: no clipped words, no column narrower than four characters, seed buttons wrap onto a second row.

## QA

First run: 1 failure (phone 250% narrow column: h1, legend lines and sheet headings). Second run: pass. After the Unslop fixes: 2 failures (the visually hidden status line), reverted; final run 39 of 39 checks pass. Earlier reports are in qa/history/.
