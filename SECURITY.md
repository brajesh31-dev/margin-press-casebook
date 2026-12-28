# Security policy

## Current boundary

This is a static template. It has no backend API, authentication, payment, messaging, file upload, analytics or contact submission. Project, note and stage content is generated from a local JSON file; text is escaped by the build function. Browser interaction uses DOM properties and `textContent`, not untrusted HTML insertion. The contact demonstration deliberately handles only a local text preview.

All generated pages carry a Content Security Policy limiting resources to the same origin, disabling network connections, embedded objects and real form actions. The theme preference is the only localStorage write. The source and generated site include no secrets or credentials.

The project has no runtime npm or Python dependencies. GitHub workflow actions are pinned; Dependabot tracks the action pins. GitHub Pages has a separate deployment job, and ZIP releases must pass an exact successful Pages and CodeQL workflows on the same commit before a separate manual release write job is allowed.

## Reporting

Use private vulnerability reporting where the repository owner enables it. Otherwise contact the repository owner without disclosing exploit details publicly. Include a reproducible path, exact commit, affected browser, viewport and a minimal synthetic proof. Never attach personal records, private client content or production tokens.

Security reports should describe the actual trust boundary, the input that crosses it, and the observable consequence. A template issue without a real security impact belongs in the normal defect template.

## Maintenance

When adding features:
- Prefer local deterministic behavior and safe native HTML controls.
- Keep user text separate from markup and do not use dynamic evaluation.
- Reassess the CSP, privacy notice, data handling and permissions before introducing an external API, real contact form, analytics or embeds.
- Do not expose secrets through build variables or the public Pages artifact.
- Validate the exact deployed commit, not only a local build.
- Do not bypass failed checks, impersonate a user or disclose private reports.

No security review can guarantee the safety of arbitrary changes or a future hosting environment. This policy describes the reviewed local template boundary.
