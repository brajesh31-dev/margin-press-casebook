# Deployment, SEO, and release controls

## Prepare your deployment

Set `base_url` in `src/content.json` to your intended public HTTPS address, with a trailing slash. For a GitHub project Pages URL, it includes the owner and repository path. Update the fictional studio and sample client material if publishing a real portfolio. The initial demo intentionally states its fictional nature.

Build and verify the exact source:

```sh
python3 tools/make-art.py
python3 tools/build.py
python3 tools/verify.py --deterministic
```

Commit the authored source and matching generated `site/`. Enable GitHub Pages with GitHub Actions as the publishing source. The provided Pages workflow builds, verifies and runs actual browser tests, then uses a separate deployment job with Pages and identity-token permissions. No deployment should occur if the browser gate fails.

The [live production preview](https://brajesh31-dev.github.io/margin-press-casebook/) passed the initial [Pages gate](https://github.com/brajesh31-dev/margin-press-casebook/actions/runs/52205242867). All 13 canonical routes, the sitemap and robots returned HTTP 200 and matched the generated files byte for byte. For a new release, independently check the exact current SHA, Pages and security gates.

## Metadata

Each ordinary route has its own title, meta description, canonical URL, Open Graph title/description/image and a small WebPage structured-data object. The sitemap is generated from canonical routes and excludes the not-found page. Robots includes the intended sitemap URL. The error page has a noindex directive.

The shared social image is an original SVG concept graphic. Some external preview services do not support SVG cards; before production marketing, replace or complement these with a licensed PNG/JPEG image and update the metadata accordingly. This template does not promise a specific search ranking or social preview appearance.

Keep slugs stable and use descriptive titles. Alt text should describe actual images. Avoid publishing empty demo pages, fabricated client results or duplicate canonical URLs. Search state and stage URLs do not receive separate canonical routes.

## Release workflow

The release workflow is deliberately manual. It requires the exact current main SHA and a new semantic version tag. It first checks that the named Pages workflow succeeded on that exact source and re-verifies the deterministic local archive. The `attach` flag defaults false, so verify-only checks do not create a release.

If attachment is explicitly enabled, a separate write-permission job rechecks the current main SHA and the successful Pages and CodeQL gates, stops when an existing release/tag is found, generates the exact ZIP+SHA256SUMS+manifest, and attaches only the new version. It has no package registry permissions and does not overwrite existing assets.

The release ZIP includes reusable source, authored graphics, documentation, governance, workflows and generated static pages. It is not a Framer file, Marketplace import, npm package or hosted application service.

## Hosting beyond GitHub

Any static host capable of serving directory index files can serve `site/`. Deploy the directory contents rather than putting an additional nested folder around them. Match the configured base URL to the actual host and its path; confirm the not-found behavior separately. If your host adds analytics or form features, evaluate those independently and update the privacy notice.
