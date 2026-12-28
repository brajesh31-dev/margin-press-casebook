# Verification and troubleshooting

## Rebuild and static check

```sh
python3 tools/make-art.py
python3 tools/build.py
python3 tools/verify.py --deterministic
```

The static validator checks the generated public artifact: route counts, canonical metadata, internal links and resources, unique page IDs, label targets, image dimensions/alt attributes, privacy boundary, stage tab and panel counts, sitemap and robots, SVG validity, no external resource URLs and JavaScript syntax. With `--deterministic` it builds two fresh temporary copies and compares every output byte against each other and the provided site.

Run `node tools/interaction-model-check.mjs` to exercise the real app script against a synthetic DOM contract. The local test passes for filter intersection/empty/reset, stage keyboard and endpoints, menu Escape, theme storage, brief whitespace validation, plain-text preview, invalidation and clear. It deliberately does not claim an actual browser or visual pass.

Run `python3 tools/preview-check.py` for a local loopback HTTP serving check. It verifies every generated file byte-for-byte and uses directory index URLs for actual page entrypoints; it does not render pages. The local check passed for 32 generated files.

Current local result: PASS for 14 HTML routes, 13 canonical sitemap entries, 267 internal links/resources, 61 page IDs, 37 image references, 13 original SVGs and 12 paired stages.

## Browser check

The browser test uses a loopback static server and an existing Chrome/Chromium through its DevTools Protocol. It uses Node's built-in WebSocket and fetch for the local debug connection, not a website runtime dependency. The browser starts with an isolated temporary profile. The test never installs a browser or downloads media.

```sh
BROWSER=/path/to/chrome node tools/browser-check.mjs site
```

The matrix:
1. Visits all 14 routes at 930, 390 and 320 px with both normal and reduced-motion settings (84 route combinations).
2. Checks actual width, document overflow, main landmark, one H1 and decoded local images.
3. Uses the actual work controls: category plus conflicting search, zero results, clear and a direct URL restoring a filtered result.
4. Visits every case with an explicit stage URL, tests keyboard End/Home, next/previous, disabled endpoints and a single visible tab panel.
5. Tests local brief preview with HTML-looking input, verifies it remains text, and clears the form.
6. Exercises mobile menu expansion and Escape focus restoration, theme persistence and a custom 404.
7. Fails on unapproved external network activity, missing local resources, downloads or browser errors.

### Current local status

The installed launcher points to a missing Chromium binary. The Playwright module also reports all browser executables absent. No installer or workaround was attempted. Static and browser test syntax passed. The initial [hosted Pages gate](https://github.com/brajesh31-dev/margin-press-casebook/actions/runs/52205242867) passed 84 real browser route/viewport/motion combinations, the interactive scenarios, actual deployment and the production route byte checks. Initial CodeQL scanning exposed four findings in the test tooling. The local repair removes dynamically interpolated executable selectors/values in favor of fixed CDP function declarations with structured arguments, and verifies SVG namespace URLs by exact parsing; nine negative fixtures passed. Fresh hosted verification and a zero-open-findings security review are required before releasing the corrected archive.

## Troubleshooting

| Problem | What to inspect |
|---|---|
| Missing artwork | Check the exact project slug and stage key; corresponding SVG filename and valid viewBox |
| Broken case URL | Check generated route and unique slug; ensure source and generated tree use same base URL |
| 404 styling missing locally | The deployment-intended 404 uses the configured base path; exercise it through the browser script's subpath server |
| Stale generated output | Rebuild from a clean output directory after removing a project or note |
| Empty work list | Clear the search and category selection; verify project card categories and route |
| Stage not selected from URL | Use the actual stage key, not title; invalid values fall back to first |
| Form preview unavailable | JavaScript is required; this demo intentionally has no external submit endpoint |
| Browser launch failure | Point BROWSER to an existing executable; do not mark an unrun check passed |
| Pages workflow failure | Inspect exact job logs and commit; fix cause before redeploying or creating release |

## Reusable release ZIP

After checks, create a local immutable candidate archive:

```sh
python3 tools/package-release.py --output release-dist
(cd release-dist && sha256sum --check SHA256SUMS)
```

The ZIP script includes explicit source, documentation, governance and generated site paths with deterministic timestamps and a per-file manifest. It does not publish anything.
