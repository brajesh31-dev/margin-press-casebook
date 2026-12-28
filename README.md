# Margin Press Casebook

**An editorial casebook for the decisions behind the work.** Margin Press Casebook is an original, dependency-free multipage process journal and portfolio template. It pairs four full case narratives with twelve original visual stages, three independent articles and a considered case-outline tool. Its fictional edition uses an oversized serif, measured margins, warm paper and an editorial blue register. Each case gives the reader a brief, the actual design decisions, and a clearly labelled fictional outcome instead of an invented performance metric.

![Morrow Editions — original fictional graphic design sample](src/assets/morrow-editions-edition.svg)

> **Live preview:** [Margin Press Casebook](https://brajesh31-dev.github.io/margin-press-casebook/) is an original GitHub Pages portfolio template. The initial 13 canonical pages are live and byte-verified. Archive release requires successful exact-commit hosted checks and security review. The sample editor, projects, clients, dates and graphics are fictional; replace them with your own accurate content before launch.

## Contents

- [What you get](#what-you-get)
- [Quick start](#quick-start)
- [How the template works](#how-the-template-works)
- [The four concept projects](#the-four-concept-projects)
- [Customising content and visual system](#customising-content-and-visual-system)
- [Accessible interactions](#accessible-interactions)
- [Publishing](#publishing)
- [Testing and quality](#testing-and-quality)
- [Repository map](#repository-map)
- [Documentation](#documentation)
- [Originality and license](#originality-and-license)

## What you get

| Part | Contents |
|---|---|
| Home | Editorial hero, casebook index, editorial principles, margin notes |
| Work | All four example cases with category filters, search, empty state and reset |
| Case study | Four individually generated routes; 12 total original process studies; accessible filmstrip, URL stage links, outcomes and credits |
| Colophon | Fictional editorial introduction, reading lenses and approach |
| Notes | Index of three authored articles and three standalone readable pages |
| Outline | Local-only case-study outline builder, native field validation, text preview and clear. No message sending or service integration |
| Privacy | Actual local demo data boundary and template launch guidance |
| Error | Custom 404, excluded from search indexing |
| Design | Responsive print-inspired system, original authored SVG graphics, light/dark theme, reduced-motion support |
| Engineering | Static JSON-driven build, no runtime dependencies, deterministic output, test scripts and manual release workflow |

There are 13 canonical routes plus a custom 404 at the initial content count. All pages are real generated HTML rather than a client-only route mock. The project and note cards lead to meaningful complete pages. No external API, tracking, third-party fonts, media or contact service is included.

## Quick start

Requires Python 3.10+ to generate and Node 22+ to validate JavaScript. No npm install or Python package install is needed for building the site.

```sh
python3 tools/make-art.py
python3 tools/build.py
python3 tools/verify.py --deterministic
node tools/interaction-model-check.mjs
python3 tools/preview-check.py
python3 -m http.server 8000 --directory site --bind 127.0.0.1
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) for the homepage. The normal page links and process features work under a simple static server. Use the supplied browser gate to check a deployment-style subpath, including the custom 404 routing. The 404 intentionally uses the configured deployment base path because a static host can return the page at any unknown URL depth.

```sh
BROWSER=/path/to/existing/chrome node tools/browser-check.mjs site
```

The script needs an existing Chrome/Chromium executable; it does not install or download one. It creates a temporary local browser profile and a loopback server, then removes those temporary resources. Use the GitHub Pages workflow to obtain hosted proof.

The ready-to-view generated `site/` directory is included. It is the deployment artifact, not the primary editable source, so regenerate it after changes.

## How the template works

```mermaid
flowchart TD
    A["src/content.json"] --> B["tools/build.py"]
    C["src/styles.css + src/app.js"] --> B
    D["Original SVG artwork"] --> B
    B --> E["Generated site/"]
    E --> F["Static checks and deterministic rebuild"]
    F --> G["Hosted real-browser matrix"]
    G --> H["GitHub Pages deploy job"]
    H --> I["Optional manual ZIP release"]
```

The content file is the single source for the project cards, case-study details, process stages and notes. No CMS service is required. A visitor follows standard links into generated pages; JavaScript enhances filtering, the filmstrip, theme switching and local form preview. Without JavaScript, the full work list and all process panels remain readable. The brief builder is deliberately unavailable rather than silently submitting a form.

The stylesheet is a small editorial system with semantic tokens and a responsive layout instead of per-page framework classes. Project imagery is original SVG with meaningful labels and a built-in aspect ratio.

## The four concept projects

| Case | Discipline | Three process stages |
|---|---|---|
| Morrow Editions | Identity / Editorial | The field, The rules, The edition |
| Vela Fieldwork | Digital / Information design | The inventory, The hierarchy, The interface |
| Common Hour | Campaign / Signage | The mark, The language, The programme |
| Loom House | Identity / Material direction | The threads, The repeat, The archive |

These are fictional design studies, not client work. There are no fabricated audience, conversion, booking, production or performance figures. The sample case studies can be replaced independently. Vela is a local interface illustration rather than real scientific or navigation software. Common Hour programme details are not real event invitations.

<p><img alt="Vela Fieldwork original abstract interface concept" src="src/assets/vela-fieldwork-interface.svg" width="48%"> <img alt="Common Hour original typographic programme concept" src="src/assets/common-hour-programme.svg" width="48%"></p>

## Customising content and visual system

1. Change the brand, intended canonical deployment URL, year and introductory text in `src/content.json`.
2. Replace fictional project fields with your own work. Keep each `slug` unique, lowercase and hyphenated. Include 2–6 ordered stages with a stable key for every project. Each stage needs a corresponding original or licensed SVG at `src/assets/{project-slug}-{stage-key}.svg`.
3. Use the title, brief, approach, outcome and credits fields to create an evidence-based project story. Tell readers what you actually did; use metrics only when you can verify them.
4. Replace the notes with your own short articles. Each note needs a unique slug, title, category, date, summary and paragraph list.
5. Adjust the color variables, text scales and spacing in `src/styles.css`. Keep visible focus indicators and test both themes.
6. Regenerate and validate before publishing. See [Content guide](docs/CONTENT.md) for the field schema and a safe example.

If you remove a project, remove its data and artwork. Clean the generated directory before rebuilding if you remove pages; the deterministic verifier will identify stale output. Keep project slugs stable once the site is public so saved links do not break.

## Accessible interactions

### Work index

Category buttons update the real project list and set `aria-pressed`. Search and category selection intersect. The count is announced through a status region, and a zero-result selection presents an actual reset action. State can be restored using `?category=Identity&q=loom`. Clearing returns all projects and moves focus to the search field.

### Process filmstrip

The stage controls are native buttons with tab semantics; only the selected tab is in the Tab order. Left/Right wrap across stages. Home/End move to the first/last stage. Previous and Next are ordinary buttons and are disabled at their respective endpoints. Each selected panel displays its own original image and decision note. A URL such as `work/morrow-editions/?stage=rules` opens the second stage directly.

This is a filmstrip and editorial comparison, not a tracing-paper stack or copied marketplace interaction.

### Local case outline

The form requires a project name and description. It builds a plain-text preview using `textContent`, not HTML insertion. Clearing removes the input and preview. The demo has no submit endpoint and its Content Security Policy blocks form submission and network connections. It is not a production contact form: if you later add a submission service, obtain the relevant consent, handle data securely, and revise the privacy notice.

### Themes and motion

The explicit theme switch works locally; only the theme preference is stored under `margin-press-theme` where browser storage is available. There is no remote theme service. The stylesheet respects reduced-motion preference, removes hover movement and suppresses transitions. Mobile navigation exposes its expanded state and closes on Escape. The site uses semantic headings, links, labels, buttons, live status regions and visible focus outlines.

See [Accessibility](docs/ACCESSIBILITY.md) for the planned actual browser coverage and remaining manual assistive-technology checks.

## Publishing

The configured canonical URL currently anticipates the repository name `margin-press-casebook`. Change `base_url` if the owner, repository name or custom domain changes. The website is a static template, not a native Framer project, remix link or Framer Marketplace distribution.

1. Build from the authored source and commit the matching generated `site/` directory.
2. Enable GitHub Pages using GitHub Actions as its source.
3. The Pages workflow runs static and actual browser checks, then deploys only the verified artifact with a separate Pages-permission job.
4. After successful exact-source Pages and CodeQL runs, optionally use the manually gated release workflow with the current main commit and a new semantic version tag. It creates a ZIP, checksum and manifest and never overwrites a release or tag. The `attach` input defaults to false.

There is no npm package publication or registry workflow.

## Testing and quality

The current local static verification passed: 14 HTML routes, 13 canonical sitemap URLs, 267 local links/resources, 61 page-unique ID declarations, 37 image references, 13 original SVGs and 12 stage tab/panel pairs. Two independent generated trees matched the committed `site/` output byte-for-byte. The real `app.js` also passed a synthetic DOM interaction test for category and search intersection, reset, stage keyboard/deep-link state, mobile menu, theme switching, local-only brief preview, validation and clear. The loopback HTTP preview independently served all 32 generated files byte-for-byte. This is not a real-browser result.

The actual browser checker is provided, with 84 actual hosted route × viewport × motion checks (14 routes × 930/390/320 px × motion/reduced motion) and separate interactive scenarios for filter intersection and reset, every case stage, mobile navigation, local brief preview, theme persistence and missing routes. It fails if any unapproved external request or download occurs.

**Local limitation:** the Chromium launcher exists in the development environment, but its binary is absent. Playwright's installed module likewise has no browser executable. No installation workaround was attempted. The [initial hosted Pages and browser gate](https://github.com/brajesh31-dev/margin-press-casebook/actions/runs/52205242867) passed the 84 real browser combinations and interactive checks on commit `5e0531b6ac2ed87277b46e0053c4889dd976f358`; actual production HTTP 200 and byte equality were verified for all 13 canonical routes, the sitemap and robots. A desktop visual inspection confirmed the editorial hero and original project imagery. The initial successful CodeQL analysis exposed four test-tool security findings; the fixes use structured CDP arguments and exact SVG namespace parsing with nine negative regression fixtures. The corrected tooling must pass fresh hosted checks and show zero unresolved alerts before the source ZIP release. No local browser pass is claimed.

## Repository map

```text
src/content.json       editable project and note content
src/styles.css         visual system and responsive layout
src/app.js             progressive native interactions
src/assets/            original, local SVG illustrations
tools/make-art.py      deterministic illustration authoring
tools/build.py         HTML, sitemap, metadata, robots generator
tools/verify.py        static and deterministic validation
tools/interaction-model-check.mjs synthetic DOM contract gate
tools/preview-check.py local HTTP serving gate
tools/browser-check.mjs actual browser gate (existing Chrome)
tools/package-release.py reproducible template source/site ZIP
site/                  generated deployable static output
docs/                  implementation, content, accessibility and launch guides
.github/               verification, Pages, release and contribution workflow files
```

## Documentation

- [Content model and editing](docs/CONTENT.md)
- [Visual design system](docs/DESIGN.md)
- [Architecture and interaction contracts](docs/ARCHITECTURE.md)
- [Accessibility and responsive verification](docs/ACCESSIBILITY.md)
- [Testing and troubleshooting](docs/TESTING.md)
- [Deployment, release and SEO](docs/DEPLOYMENT.md)
- [Security and privacy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)
- [Original graphics and rights](NOTICE.md)

## Originality and license

The public Framer marketplace listings [Tracing](https://www.framer.com/marketplace/templates/tracing/), [Caseform](https://www.framer.com/marketplace/templates/caseform/) and [RECTO](https://www.framer.com/marketplace/templates/recto/) were reviewed only for broad portfolio needs: process storytelling, clear case-study navigation and readable editorial structure. Margin Press uses its own visual identity, original content, vector art, code and filmstrip behavior. No marketplace template, source code, asset, font file or paid remix is included. This project is independent and not affiliated with those creators or Framer.

See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md). No claim is made to third-party trademarks or template rights.
