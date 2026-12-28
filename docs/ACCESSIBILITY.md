# Accessibility and responsive behavior

This template follows practical inclusive design patterns, but does not claim a formal conformance certification. Actual conformance depends on the content, hosting and future modifications. Review your real site with assistive technology and different browsers before launch.

## Semantics and focus

Pages provide a skip link to the main landmark, a single H1, meaningful secondary headings, native navigation links and clearly labelled buttons. Inputs are associated with labels. Original images include descriptive alt text; the miniature stage tab images are decorative because the tab's visible label already identifies the stage.

The primary stage tab has a normal tab stop and other tabs are reachable through arrow keys. A tab's `aria-controls` references its associated panel, and the panel references the tab. The tablist's keyboard behavior includes Left/Right and Home/End. Previous and Next buttons expose disabled endpoints.

Category buttons have pressed state and the work-result count uses a status region. Reset restores the entire list and search focus. The contact preview uses a status region and a focusable plain-text preview that can be selected manually.

## Responsive targets

The design intends to work at wide desktop, tablet and small phones. The hosted browser matrix checks 930 px, 390 px and 320 px with both motion preferences. It tests the actual document width, absence of horizontal overflow, image decode and a single main H1 on all 14 generated routes. At smaller widths:
- grids become single columns;
- the hero uses the same readable hierarchy without moving content out of document order;
- process thumbnails stay readable as a compact filmstrip;
- navigation can expand via a native button and closes on Escape;
- form fields no longer use narrow paired columns.

## Motion

The CSS responds to `prefers-reduced-motion: reduce`. Hover transforms and animations are suppressed; normal state changes are immediate and understandable without movement. Do not add scrolling or autoplay effects that obscure primary content.

## Contrast and theme

The original light/dark palettes were designed around readable primary text, muted supporting copy and a visible focus border. Recheck contrast when changing colours; line colours and decorative accents are not a substitute for textual labels. Dark mode changes the interface rather than applying a filter to artwork. The source colour-pair calculation for ordinary text gives light primary 12.66:1, muted 6.25:1 and accent 6.72:1 on paper; dark primary 13.42:1, muted 8.95:1 and accent 9.12:1. These are token-level calculations, not a complete rendered-page audit.

## Progressive enhancement and no-JS

Without JavaScript, work cards, full case studies, articles and navigation are still available. Every stage panel remains visible in source order. Work filter controls, theme switch and local brief preview are only shown after their behavior initializes. The contact page explains that no submission is available.

## Current verification limitation

The local static verifier confirms heading counts, local links, label/ARIA references, unique IDs, image alt/dimensions and the no-JS stage structure. It is not a substitute for keyboard or screen-reader testing. The local Chromium binary is unavailable; the initial [hosted browser gate](https://github.com/brajesh31-dev/margin-press-casebook/actions/runs/52205242867) passed 84 route/viewport/motion combinations and genuine keyboard, pointer, local form and navigation tests. A visual inspection of the live homepage was performed. Manual screen-reader testing, text zoom and a human visual review remain recommended before commercial use.
