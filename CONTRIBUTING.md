# Contributing

Margin Press is a compact but complete static portfolio template. Contributions should improve real portfolio usability, visual craft, accessibility, documentation or reproducibility. Avoid adding a dependency when native browser features suffice.

## Development workflow

1. Start with the editable `src/` directory. Keep content truthful and all example material fictional.
2. Make an independently meaningful change; do not churn files or create artificial issues/PRs.
3. Regenerate illustration assets if their authoring source changed, then rebuild static pages.
4. Run `python3 tools/verify.py --deterministic`. It checks unique IDs, internal links, local resources, stage pairings, metadata, sitemap and deterministic output.
5. Run the actual browser checker where Chrome is already installed. Do not claim browser success if it was unavailable.
6. Test keyboard focus, 320 px width, both themes and reduced motion for relevant visual changes. If adding a new interaction, exercise both success and empty/error conditions.
7. Include both the authored source and matching generated site. Documentation must reflect actual implementation.

## Design and content

Follow the restrained typography and print-inspired rhythm. New projects need distinct visual content and honest explanatory notes, not recolors or fictitious outcomes. Original or appropriately licensed imagery must be clearly attributed. Do not copy marketplace templates, third-party marks or protected assets.

Changes to contact handling require particular care: the default local preview is intentionally not a real message submission. Any integration needs separate security and privacy review and accurate documentation.

## Reviews

Use the pull request template, attach only synthetic or public screenshots, and describe precise checks that actually ran. Keep main deployable. A maintainer should inspect the change and its generated output before merging. Releases use a manual exact-SHA gate; do not overwrite a tag or existing asset.
