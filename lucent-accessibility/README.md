# LUCENT — Emergency Information Accessibility

A deterministic design-token auditor for emergency information interfaces. It checks declared opaque sRGB color pairs against WCAG contrast thresholds and reports explicitly declared color-only semantics independently of contrast. It recommends the closest eligible color in a bounded candidate palette using squared Euclidean distance in normalized sRGB.

## Reproduce

Node.js 24 (native TypeScript stripping, no npm dependencies); Python 3.12 for the static report.

```sh
node --test lucent.test.ts
node evaluate.ts
python ../scripts/render_civil_review_dashboards.py lucent-accessibility
```

Open `index.html` for the offline demonstration. To audit a declared palette, create a JSON array of cues and run:

```sh
node audit_file.ts cues.json
```

Example cue:

```json
[{"id":"warning-label","foreground":"#E8EEF0","background":"#0B1013","kind":"text","colorOnly":false}]
```

`kind` is `text`, `large-text`, or `graphic`; the caller must establish actual size, weight, adjacency and semantic classification. Omitting `colorOnly` yields a review-required issue. The ratio is never rounded before checking 4.5:1 for normal text or 3:1 for large text and meaningful graphics. Suggested replacement colors cannot resolve color-only meaning. Add visible labels, patterns or shapes as appropriate.

## Evaluation and limitations

Ten hand-labelled synthetic fixtures match all ten expected issue sets, including boundary contrast and semantic cases; six automated tests exercise mathematical invariants and validation. The fixtures are a bounded correctness exercise, not a representative sample of websites. The tool does not inspect the DOM, composite alpha colors, detect font size, simulate all color vision conditions or certify WCAG compliance. Manual and assistive-technology review remains necessary. A small TypeScript implementation is sufficient for this MVP; Rust is not required for this workload.

## Sources

- [W3C WCAG 2.2](https://www.w3.org/TR/WCAG22/), success criteria 1.4.1, 1.4.3, and 1.4.11.
- [W3C Understanding Non-text Contrast](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast).
- [MinTIC Resolution 1519 of 2020](https://gobiernodigital.mintic.gov.co/692/articles-178657_resolucion_1519_2020.pdf), Colombian public-sector accessibility context.

Fixtures and results are original synthetic evidence; source standards retain their own terms.
