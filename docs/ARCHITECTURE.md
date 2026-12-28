# Architecture and interaction contracts

Margin Press has no client-side framework, backend or runtime dependency. Python's standard library generates ordinary static HTML and supporting metadata from JSON. A small JavaScript file enhances four isolated interaction areas.

```mermaid
flowchart LR
    JSON["Editable JSON"] --> BUILD["Static generator"]
    SVG["Original graphics"] --> BUILD
    CSS["Visual tokens"] --> BUILD
    JS["Progressive JS"] --> BUILD
    BUILD --> ROUTES["Real static pages"]
    ROUTES --> FILTER["Work filter/search"]
    ROUTES --> STAGE["Case filmstrip"]
    ROUTES --> BRIEF["Private local preview"]
    ROUTES --> THEME["Theme preference"]
```

## Build and output

- `tools/make-art.py` produces the twelve original concept illustrations deterministically.
- `tools/build.py` validates project and article slugs, stage counts and corresponding assets.
- All text is escaped for HTML; URLs use validated slugs and a configured HTTPS base.
- Generated pages link to local relative assets and canonical routes. The custom 404 uses the configured deployment base path.
- The accompanying sitemap, robots file and metadata are produced from the same content source.
- `site/` is the full output, not a client-side application shell.

## Work filter contract

The work index has native category buttons and a search field. A project is visible if its category matches the selected category (or all is selected) **and** its searchable content contains the normalized query. Both controls update the status region; a zero-result state presents a reset button.

Query parameters restore state on reload. The URL is updated with `history.replaceState` to avoid a history entry for every keystroke. Search does not query an external database; it works against the four local DOM records.

## Stage filmstrip contract

Each case has ordered stage keys and an equal number of tab/panel pairs. A selected tab has `aria-selected=true`, `tabindex=0`, and its corresponding panel visible. Other panels are hidden only when JavaScript runs. Left/Right wrap around; Home/End jump to endpoints. Buttons for previous and next clamp within the valid range.

Selecting a stage writes its stable key to the page URL with `history.replaceState`. Invalid keys fall back to the first stage. This process is not a page-navigation API; it modifies only local content on the current case.

## Theme and navigation

The theme preference uses one local storage key. The code handles unavailable storage with a safe light default. Choosing a theme updates an explicit root data attribute and the button's pressed/label state.

On narrow screens, mobile navigation has an expanded state and Escape returns focus to its toggle. Without JavaScript, navigation is visible. The theme button and interactive-only controls are hidden until their handlers initialise.

## Brief preview

The contact screen is a fictional local text composer. Required fields are checked with native validation and additional whitespace checks. A submitted preview is formatted from input values into a DOM `textContent` assignment. There is no fetch, XHR, navigation, database, mailto link, tracking service, clipboard API or storage of the form. The CSP also blocks real form submission and connections.

Editing an input invalidates the old preview, avoiding a misleading stale result. Clear resets the form and moves focus to the project field. The template must not be presented as a functional external contact form.

## Distribution

The GitHub Pages workflow builds and validates the actual static artifact, then deploys in a separate job. The optional manual release workflow requires a successful exact-commit Pages and CodeQL runs and creates a deterministic ZIP of source, docs and generated site, never a package registry version.
