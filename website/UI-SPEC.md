# UI spec: resize-window sheet

## Audience and job

A computer architecture researcher who knows page tables and cuckoo hashing, reading for about five minutes. The job: see what Elastic Cuckoo Page Tables (ASPLOS 2020) set out to do, what we reproduced from it, and then check our extension on one saved evaluation seed, compare it with another seed and export the evidence.

## Visual direction from the research object

The object is a hash table being resized while it keeps taking inserts. The elastic design moves entries from the old table to the new one a few at a time during each insert; the resize window is the stretch of inserts during which both tables are live. Our extension changes how fast that window closes. So the page is drawn like a sheet from a processor manual: ruled rows, fixed-width counts, quiet paper, and one magenta overprint colour used only for the resize window under the adaptive rule and for the accent control.

## Type pairing

- Palatino (system serif, fallback Book Antiqua, Georgia) for headings and running text.
- Verdana for labels, buttons and chart axis text.
- Andale Mono (fallback Menlo, ui-monospace) for seeds and counts, with tabular figures.

## Palette with contrast

Light: page #f6f4ee, sheet #ffffff, ink #1c1b19 (15.65 on page), muted #5a564e (6.64), accent #b809b8 (5.07 on page, 5.57 on sheet), fixed-arm bar #6f6a60. Dark: page #16151a, sheet #201f25, ink #ecebe6 (13.7 on sheet), muted #a9a59b (6.65), accent #e57ae5 (6.42). Every pair is listed in palette.json. Hairlines are the muted ink at low opacity.

## Spacing

A 4 px base: 8, 12, 16, 24, 40. Sheets use 24 px padding. Text measure capped at 68 characters.

## Layout archetype

Page-walk sheet. First screen: the question, the paper result, our finding with its denominator and the control, one saved seed drawn as two resize rules, and one action (go to the seed bench). Then the paper half and our half side by side under headings that name their own setting. Then the seed bench: a seed list, the evidence sheet, a compare picker and the export. Then one measured chart. Then closed disclosures for methods, limits, evidence, sources and licenses.

## Signature visualisation

Resize rule: for one seed, two horizontal rules drawn on one scale of 8192 inserts. The fixed one-step rehash rule spans the whole 8192; the adaptive rule is a stub of 131 to 228 inserts. Under each rule a second bar shows that arm's failures, with the part that fell inside its resize window filled (grey for fixed, magenta for adaptive).

## Measured chart

One chart: five pairs of dots, fixed and adaptive failures per seed on a shared axis from 0, joined by a hairline, the paired difference printed at the end of each row.

## Control states

Seed buttons and the compare select: default with a hairline border, hover with a sheet step, focus with a 2 px accent outline offset 2 px, selected with the accent fill and white text plus `aria-pressed`. 44 px minimum targets. Export disabled never; it always reflects the current selection.

## Motion

One optional walk-through that steps the five seeds once, user-started, 1.2 s per step, pausable, stops on a hidden tab, and under reduced motion jumps straight to the last step with the Play button hidden.

## Copy tone

Plain and specific. Every count carries its denominator. Differences from the paper are stated as setup differences next to the setting they belong to. No headline about the baseline differences.

## References used

- Intel 64 and IA-32 Software Developer's Manual, volume 3, paging chapter: ruled tables and monospace field widths for counts.
- The paper's own Figure 13 (attempts over occupancy, with the resize marked): the idea that the resize window is the thing to draw.
- Edward Tufte, The Visual Display of Quantitative Information: the dot-pair chart with one shared axis from zero instead of two bar charts.
- Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used once or twice per screen, sentence-case labels, no gradients or glows.
