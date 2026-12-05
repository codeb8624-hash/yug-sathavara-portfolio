# Yug Sathavara — Portfolio Website

A single-page editorial portfolio for a junior full-stack developer, built with semantic HTML5, locally compiled Tailwind CSS, and vanilla JavaScript. The visual system is documented in [`DESIGN.md`](DESIGN.md).

**Live URL:** https://yug-sathavara-portfolio-v2.vercel.app/

## Repository contents

| File | Purpose |
| --- | --- |
| `index.html` | Complete page: content, metadata, styles, interactions, and progressive enhancement |
| `styles.css` | Generated Tailwind build; committed so deployment needs no build step |
| `tailwind.input.css` | Tailwind source entry (`@tailwind base/components/utilities`) |
| `tailwind.config.js` | Design tokens, font stacks, and content scan path |
| `og-image.png` | 1200×630 social preview card |
| `robots.txt` | Crawler allow-list |
| `DESIGN.md` | Canonical visual system, component rules, motion, and banned patterns |
| `backend/` | FastAPI API, database models, auth/RBAC, telemetry, audit trail, and tests |
| `doc/` | Product, technical, and agent specifications |

The repository contains the API-aware portfolio frontend and the FastAPI backend in [`backend/`](backend/README.md). API access is opt-in through `window.PORTFOLIO_API_BASE`. When configured and reachable, the frontend loads project data from `/api/v1/projects`, submits inquiries to `/api/v1/inquiries`, and records one privacy-safe view per project. Without a configured API, it makes no API request: the built-in project cards and a prefilled `mailto:` draft keep the static deployment usable and console-clean. The backend has not been deployed.

## Features

- **Editorial systems layout:** asymmetric 12-column hero, 5/4/3 metric bento, 2×2 project ledger, and a four-column technical matrix.
- **Live project data (opt-in):** when `window.PORTFOLIO_API_BASE` is configured, `GET /api/v1/projects` replaces the ledger with validated, safely rendered cards; the static cards remain the no-JS and offline fallback.
- **Project filtering:** race-free category and repository-visibility filters with `role="group"`, `aria-pressed`, and an active state that keeps its contrast on hover.
- **Architecture inspector:** accessible modal with focus trapping, `Escape` dismissal, scroll lock, focus restoration, inert background content, and safe DOM rendering.
- **Inquiry dispatch (opt-in):** with an API base configured, the composer posts `name`, `email`, and `message` as JSON, shows loading/double-submit protection, explains `422` field errors, honors `429`/`Retry-After`, and offers a prefilled email draft if the API is unreachable. Without an API base, the composer prepares the email draft directly.
- **Honest project actions:** public repositories open on GitHub; private case studies route to `#contact` as “Request Walkthrough,” landing focus in the contact section.
- **Clipboard feedback:** copy buttons report success only after a resolved write; failures return a manual-copy message.
- **Mobile navigation:** absolute overlay drawer with `aria-expanded`, accurate labels, outside-click close, `Escape` close, and a header that does not grow.
- **Motion with control:** reveal-on-scroll, tactile button/card shifts, and a ticker with a dedicated Pause/Play button.
- **Resilience:** content remains visible with JavaScript disabled, when the API is not configured or unreachable, and in print; non-functional filter/modal controls are hidden, and reduced-motion preferences stop continuous motion.
- **Accessibility:** skip link, strong `:focus-visible` rings, 44px targets, AA contrast for small text and controls, labelled form fields, and status live regions.
- **Metadata:** canonical URL, description, Open Graph/Twitter cards, theme color, inline SVG favicon, and JSON-LD `Person` schema.

## Backend API

The [`backend/`](backend/README.md) service provides:

- Health, filtered project listing, and stable project slugs.
- Validated, rate-limited inquiry intake with an admin-only inbox.
- JWT access tokens, `HttpOnly` refresh cookies, admin RBAC, and audit logs.
- Privacy-safe daily project-view telemetry using keyed visitor hashes.
- XAMPP MariaDB/MySQL persistence on port `3307` via PyMySQL, with SQLite fallback for isolated tests.
- Security headers, explicit CORS, sanitized validation errors, and adversarial pytest coverage.

Run `python -m pytest -v` from `backend/` to execute the current **72-test** suite. The frontend integration was verified separately in Chromium: the live API path, category/visibility filters, modal telemetry, inquiry submission, fallback, `422`, `429`, network failure, no-JS, print, links/labels, in-flight filter races, focus preservation, and double-submit protection all passed. A static-only run also confirmed zero API requests, zero console/page errors, and the email-composer fallback. See [Quality checks](#quality-checks).

## Editing content

### Project cards

The backend is the source of truth when it is configured and reachable. The four `<article class="project-card">` blocks inside `#projectsGrid` in `index.html` are the no-JS/offline fallback and are also the visual reference for dynamically loaded cards. Each fallback card carries `data-category`, `data-visibility`, and `data-slug` for filtering and modal lookup:

- `web` — GCET Event Management System
- `ai` — Summra AI
- `erp web` — SVM School Management System
- `erp` — Hariom Machinery ERP

The “All” count updates from the API response; keep the fallback count and the “04 Selected Systems” copy in the hero, metric bento, and footer aligned when the seeded project set changes.

### Architecture modal

Update the `projectDetails` object in the script near the bottom of `index.html` for curated copy. API projects are merged by slug and reuse this content; unknown slugs derive modal content from the API fields. Keep this data aligned with the backend seed and the visible card copy. Private entries must use:

```js
repoUrl: '#contact',
private: true
```

Public entries must use a verified repository URL and `private: false`. The modal switches its CTA label, target, and `rel` attributes automatically.

### API connection

API access is intentionally disabled until `window.PORTFOLIO_API_BASE` is set before the main inline script. This keeps a static deployment from requesting a non-existent `/api/v1` and logging a network error. To enable a separately hosted API:

```html
<script>window.PORTFOLIO_API_BASE = 'https://api.example.com/api/v1';</script>
```

For an API served from the same origin, use:

```html
<script>window.PORTFOLIO_API_BASE = '/api/v1';</script>
```

The value may be an origin or an API path. A bare origin gets `/api/v1` appended, an `/api` ending gets `/v1`, and an explicit `/api/v1` path is preserved. Root-relative (`/api/v1`), `http:`, and `https:` values are accepted; empty, malformed, protocol-relative, query-bearing, and hash-bearing values disable API access. Requests time out after 8 seconds. Project failures keep the static cards; inquiry failures surface a status message and a prefilled email link.

### Contact details

Update the email and phone in all of these places:

- Contact chip buttons and `mailto:`/`tel:` links
- Footer email link
- `CONTACT_EMAIL` and `buildMailtoUrl()` in the inline script
- JSON-LD `email` field
- Metadata/descriptions if they mention contact details

### Metadata before deployment

If the domain differs from `yug-sathavara-portfolio-v2.vercel.app`, update:

- `<link rel="canonical">`
- `og:url`, `og:image`, `twitter:image`
- JSON-LD `url`

The social image must stay at the repository root as `og-image.png` (1200×630).

## Design tokens

The source of truth is [`DESIGN.md`](DESIGN.md). The implementation uses:

- Tailwind color tokens: `paper`, `surface`, `ink`, `ash`, `hairline`, `vermilion`, `vermilionDark`, `amber`, `sage`
- Inline component CSS in `index.html` uses the same literal hex values for cards, buttons, the skip link, focus rings, and the ticker
- Fonts: Space Grotesk (display), Plus Jakarta Sans (body), JetBrains Mono (technical)

`#C23000` is the accessible small-text/button accent. `#E63900` is reserved for large or decorative accents. Do not use pure black; the darkest value is `#121212`.

## Local preview

The frontend works alone, using its static project cards and the email fallback:

```powershell
python -m http.server 8123 --bind 127.0.0.1
```

Open `http://127.0.0.1:8123/`.

To exercise the live API, start the backend in a second terminal (see [`backend/README.md`](backend/README.md) for database and environment setup):

```powershell
cd backend
$env:JWT_SECRET_KEY = "replace-with-a-32-character-or-longer-secret"
$env:TELEMETRY_HASH_KEY = "replace-with-a-separate-32-character-secret"
uvicorn app.main:app --reload
```

The static server on `8123` and the API on `8000` are different origins, so temporarily add this immediately before the main inline script in `index.html`:

```html
<script>window.PORTFOLIO_API_BASE = 'http://127.0.0.1:8000/api/v1';</script>
```

Reload the page. Remove the override when done. For a same-origin deployment or reverse proxy, set the value to `/api/v1` instead. CORS already allows `http://127.0.0.1:8123` and `http://localhost:8123` in development.

## Rebuilding the stylesheet

`styles.css` is generated and committed. Rebuild it after adding new Tailwind utility classes or changing tokens:

```powershell
npx --yes tailwindcss@3.4.17 -c tailwind.config.js -i tailwind.input.css -o styles.css --minify
```

Content-only edits that reuse existing classes do not require a rebuild. Do not edit `styles.css` directly.

## Deployment

The site is fully static. Deploy the repository root with any static host:

- **Vercel / Netlify:** no build command; publish the repository root.
- **GitHub Pages:** publish the root branch/folder.

Required deploy files:

```text
index.html
styles.css
og-image.png
robots.txt
```

Keep `tailwind.config.js` and `tailwind.input.css` in the repository for future style rebuilds. External requests are limited to Google Fonts; if fonts fail, the system sans/mono fallbacks remain readable.

The static site still renders without the backend and makes no API request until one is configured. For a same-origin API, set `window.PORTFOLIO_API_BASE = '/api/v1'` before the main script; for a split deployment, set the full API origin and add the site origin to the backend's `CORS_ORIGINS`. The FastAPI service is a separate deployable and remains undeployed; see [`backend/README.md`](backend/README.md) for its environment, database, and production requirements.

## Quality checks

```powershell
npx --yes html-validate index.html
```

Automated Chromium integration checks used for this build (12/12 passed):

- Live API render: 4 validated projects, correct public/private badges, truthful GitHub vs. “Request Walkthrough” actions.
- Category and visibility filters, including filters selected while the project request is still in flight.
- Modal data merge and exactly one `POST /api/v1/telemetry/view` per project per page load.
- Inquiry `201` receipt, form reset, and preserved values after failure.
- Project API `503` fallback to static cards.
- Inquiry `422` field highlighting, `429` with `Retry-After` cooldown, and network-failure `mailto:` fallback.
- No-JS and print layouts: static cards remain visible; filters, inspect controls, and the JS composer are hidden.
- No broken internal anchors, correct labels/autocomplete/status regions, zero page errors, and zero console errors on the live path.

Additional race checks (5/5 passed) covered API-base normalization, in-flight filter state, double-submit prevention, keyboard-focus preservation across the API render, and active-filter hover contrast. A static-only browser check (2/2 passed) confirmed no `/api/v1` request, zero console/page errors and failed requests, the built-in project fallback, and the email-composer path.

Earlier responsive/motion/copy checks are unchanged: no horizontal overflow from 320–1440px, 44px targets, ticker Pause/Play and reduced-motion behavior, and accurate clipboard feedback.

Lighthouse reference runs (mobile, static fallback): Performance 95–97, Accessibility 100, Best Practices 100, SEO 100, with zero console errors.

## Content integrity

- Public repositories: [Summra-AI](https://github.com/codeb8624-hash/Summra-AI) and [SVM-school-management-system](https://github.com/codeb8624-hash/SVM-school-management-system).
- GCET and Hariom are private case studies. Do not invent public URLs or live demos for them.
- Do not add unverified production, deployment, file-count, table-count, or “verified” claims.
- Keep project descriptions aligned with what the repositories and case-study walkthroughs can actually demonstrate.

## Contact

- Email: kadiyayug3110@gmail.com
- Phone: +91 95861 70176
- GitHub: https://github.com/codeb8624-hash
- Location: Anand, Gujarat, India
