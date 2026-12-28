# Visual design system

Margin Press draws from printed catalogues and working design notebooks, not from a specific marketplace layout. The principal visual tension is between large, quiet serif headlines and compact utilitarian labels. Original artwork adds colour to a neutral paper background; the surrounding interface remains restrained.

## Tokens

Tokens live at the top of `src/styles.css`.

| Token | Light | Dark | Use |
|---|---|---|---|
| paper | #f5f1e8 | #20242d | primary surface |
| paper-alt | #ebe7dc | #2a303d | section contrast |
| ink | #292a32 | #f4eedf | primary text, button fill |
| muted | #575863 | #bec5d1 | supporting copy |
| rule | #b8b7af | #626b7a | structural dividers |
| accent | #3b5675 | #adc8f2 | emphasis and selected stage |
| focus | #185f76 | #91d3ec | keyboard focus ring |

The light palette uses warm paper, charcoal text and an editorial blue registration accent. Dark mode changes the surrounding interface only, preserving the original project graphics and their colours. A theme should never make data or state available only through colour.

The typography deliberately uses common local system fonts: Georgia/Times for editorial display, Arial/Helvetica for general copy and Courier New for catalogue labels. No font request or bundled font file is needed. Actual font rendering varies by platform; the system relies on hierarchy and proportion instead of exact font measurements.

## Composition

A single outer gutter scales from a narrow mobile margin to a desktop maximum. The casebook hero combines a short editorial headline and a large original design cover, then returns to a clear two-column work list. At small widths it becomes a natural single-column document. Reading paragraphs use a maximum measure of about 67 characters.

Project cards preserve a 4:3 art ratio. Metadata is deliberately small and structured, while the project title carries the visual hierarchy. The project grid does not contain duplicated buttons or nested conflicting links; the card is a meaningful link to its own page.

The case page opens with a large title and brief description, a labelled cover, then short editorial sections. Its process filmstrip is a distinct tabbed index, not a decorative stacked-paper illusion. The selected art and the written decision are visible together. Native tab semantics and keyboard actions keep it useful without a custom drag-only mechanism.

## Original project art

The 12 vector compositions are intentionally different:
- Morrow: book cover grammar, printing grid, publication and catalogue sheet.
- Vela: abstract sample cards, information hierarchy, fictional desktop/mobile interface.
- Common Hour: geometric mark, typography composition, poster/programme card.
- Loom House: intersecting thread illustration, repeat registers, archive and publication cover.

They are created with SVG paths, text, rectangles, circles and small authored filters. They do not contain protected photographs or external image references. The illustration is content, not the interaction itself.

## Choreography

Use subtle hover movement only as confirmation of a link or action. The crop image grows by a very small amount, the card arrow moves by a few pixels, and the primary action shifts gently. Tab, search and form state changes happen immediately. Reduced-motion mode removes those transitions and transformations.

Avoid artificial motion on every element. Let the art and the editorial rhythm do most of the visual work.

## Practical customisation checklist

1. Start with the palette and typography variables, not scattered overrides.
2. Verify text contrast in both themes with your actual chosen colours.
3. Keep clear focus outlines and at least 44 px interactive targets where practical.
4. Test single-column layout at 320 px and all artwork at its intended ratio.
5. Keep project titles and notes concise enough to remain readable at every viewport.
6. Check actual keyboard and reduced-motion behavior after adding any animation.

The [live homepage](https://brajesh31-dev.github.io/margin-press-casebook/) was visually inspected at a desktop viewport after the initial Pages deployment. Hosted browser tests passed image decode and overflow across 930, 390, and 320 CSS pixels with both motion preferences. A human review of content, contrast, zoom, mobile behavior and project-specific artwork remains recommended before a commercial launch.
