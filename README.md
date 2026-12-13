# Yug Sathavara — Portfolio Website

An editorial, project-first portfolio for a full-stack developer, built with semantic HTML5, locally compiled Tailwind CSS, locally hosted fonts, and vanilla JavaScript. The visual system is documented in [`DESIGN.md`](DESIGN.md).

The site is API-aware but fully usable as a static deployment. Project case files live on dedicated pages, not in a modal.

## Repository contents

| Path | Purpose |
| --- | --- |
| `index.html` | Home page: hero, selected-work ledger, engineering, about/experience, toolkit, contact |
| `work/` | Four case files: Summra AI, SVM, GCET, and Hariom Machinery ERP |
| `resume.html` | Print-ready résumé page with print and PDF download actions |
| `404.html` | Static not-found page |
| `styles.css` | Generated Tailwind build; committed so deployment needs no build step |
| `tailwind.input.css` | Tailwind source: tokens, components, case-study and resume styles |
| `tailwind.config.js` | Design tokens, font stacks, and content scan paths |
| `site.js` | Shared nav, reveal, copy, toast, year, local-time, and active-nav behavior |
| `case-study.js` | Case-page table-of-contents scrollspy |
| `assets/fonts/` | Self-hosted latin WOFF2 variable fonts |
| `assets/projects/` | Sanitized SVM admin-panel frame from the public showcase video |
| `assets/resume/` | Generated one-page résumé PDF |
| `og-image.png` | 1200×630 social preview card |
| `robots.txt`, `sitemap.xml` | Crawler metadata |
| `backend/` | FastAPI API, database models, auth/RBAC, telemetry, audit trail, and tests |
| `doc/` | Product, technical, redesign, and agent specifications |

## Features

- **Editorial systems layout:** oversized masked hero type, a numbered project ledger, hard rules, a 64px grid, and ink-panel diagrams.
- **Four durable case files:** each covers overview, problem, solution, features, architecture, decisions, data model, challenges, testing, and future work. Every page states its evidence level.
- **Truthful project actions:** Summra AI and SVM link to their public repositories; GCET and Hariom are private case studies that offer a walkthrough request instead of a fake repo or demo.
- **Engineering section:** backend/API, database, auth/security, retrieval, and testing notes with a real FastAPI endpoint excerpt.
- **Live project data (opt-in):** when `window.PORTFOLIO_API_BASE` is configured, `GET /api/v1/projects` patches curated rows by slug. The static rows remain the no-JS and offline fallback.
- **Inquiry dispatch (opt-in):** with an API base configured, the composer posts `name`, `email`, and `message` as JSON, prevents double submits, maps `422` field errors, honors `429`/`Retry-After`, and falls back to a prefilled email draft. Without an API base it prepares the email draft directly.
- **Résumé:** `resume.html` prints to one A4 page and links to a generated PDF built from verified facts.
- **Mobile navigation:** disclosure drawer with `aria-expanded`, accurate labels, outside-click and `Escape` close, and focus return.
- **Motion with control:** masked hero lines, one-time reveals, tactile hovers; reduced-motion users get static content.
- **Three.js hero field (progressive enhancement):** a lightweight wireframe/orbit visualization with subtle pointer response; it is decorative, pauses when the tab is hidden, renders a still frame for reduced-motion users, and leaves the hero intact when WebGL is unavailable.
- **Resilience:** content remains visible with JavaScript disabled, when the API is not configured or unreachable, and in print.
- **Accessibility:** skip link, visible focus rings, 44px targets, AA contrast, labelled fields, status live regions, and a focusable code block.
- **Performance:** self-hosted variable fonts, no third-party font requests, CLS 0, and no horizontal overflow from 320–1440px.
- **Metadata:** canonical URLs, descriptions, Open Graph/Twitter cards, JSON-LD `Person` schema, sitemap, and robots rules.

## Backend API

The [`backend/`](backend/README.md) service provides:

- Health, project listing, and stable project slugs.
- Validated, rate-limited inquiry intake with an admin-only inbox.
- JWT access tokens, `HttpOnly` refresh cookies, admin RBAC, and audit logs.
- Privacy-safe daily project-view telemetry using keyed visitor hashes.
- XAMPP MariaDB/MySQL persistence on port `3307` via PyMySQL, with SQLite fallback for isolated tests.
- Security headers, explicit CORS, sanitized validation errors, and adversarial pytest coverage.
- The backend has not been deployed. There are no live project demo URLs.

Run `python -m pytest -q` from `backend/`. The current suite collects **72 tests** (71 passed, 1 optional MySQL integration test skipped when XAMPP is unavailable).

## Editing content

### Project rows

The four `<article data-project-row>` blocks inside `.ledger` in `index.html` are the static source of truth and the no-JS/offline fallback. Each row carries `data-slug` and `data-field` hooks for the API patch. Keep row copy, case-study pages, and `backend/app/services/seed.py` aligned.

- `summra-ai` — public; Kotlin/Compose/Room, FastAPI, ChromaDB, OpenRouter.
- `svm-school-management-system` — public; PHP/MySQL/AJAX, four roles, Tailwind CSS.
- `gcet-event-management-system` — private case study; documented workflow reconstructed, no repo or demo.
- `hariom-machinery-erp` — private client work; documented module scope, no repo or demo.

If the seeded project set changes, update the ledger count, the hero index, `sitemap.xml`, and the footer's “04 case files” copy.

### Case files

Case pages live in `work/` and share `styles.css`, `site.js`, and `case-study.js`. They use root-relative paths to return to the home page (`../index.html#work`) and the résumé (`../resume.html`).

Do not add a repository, demo, screenshot, metric, or customer claim that is not evidenced. GCET and Hariom diagrams are explicitly labeled as reconstructed from documented scope, not audited source.

### API connection

API access is intentionally disabled until `window.PORTFOLIO_API_BASE` is set before the main inline script. This keeps a static deployment from requesting a non-existent `/api/v1` and logging a network error. To enable a separately hosted API:

```html
<script>window.PORTFOLIO_API_BASE = 'https://api.example.com/api/v1';</script>
```

For an API served from the same origin, use:

```html
<script>window.PORTFOLIO_API_BASE = '/api/v1';</script>
```

The value may be an origin or an API path. A bare origin gets `/api/v1` appended, an `/api` ending gets `/v1`, and an explicit `/api/v1` path is preserved. Root-relative (`/api/v1`), `http:`, and `https:` values are accepted; empty, malformed, protocol-relative, query-bearing, and hash-bearing values disable API access. Project requests time out after 8 seconds. Project failures keep the static ledger; inquiry failures surface a status message and a prefilled email link.

### Contact details

Update the email in all of these places:

- Contact section and `mailto:` links
- Footer links
- `CONTACT_EMAIL` and `buildMailtoUrl()` in the inline script
- JSON-LD `email` field
- `resume.html` header and PDF regeneration

The LinkedIn profile URL is still pending confirmation and is intentionally omitted rather than guessed.

### Metadata and deployment

The canonical metadata targets `https://yug-sathavara-portfolio-v2.vercel.app/`. If the final domain differs, update:

- `<link rel="canonical">` and `og:url` in every HTML page
- `og:image` and `twitter:image` absolute URLs
- JSON-LD `url` on the home page
- `sitemap.xml` and `robots.txt`
- `README.md` deployment notes

The repository has no configured Git remote and deployment could not be verified from this environment. Treat the target URL as pending until the site responds.

## Design tokens

The source of truth is [`DESIGN.md`](DESIGN.md). The implementation uses:

- Tailwind color tokens: `paper`, `surface`, `ink`, `ash`, `hairline`, `vermilion`, `vermilionDark`, `amber`, `sage`
- Fonts: Space Grotesk (display), Plus Jakarta Sans (body), JetBrains Mono (technical), self-hosted from `assets/fonts/`
- `#C23000` for accessible small-text/button accents; `#E63900` for large or decorative accents
- `#121212` as the darkest value; no pure black

## Local preview

The frontend works alone, using its static ledger and the email fallback:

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

Required deploy files include `index.html`, `work/`, `resume.html`, `404.html`, `styles.css`, `site.js`, `case-study.js`, `assets/`, `og-image.png`, `robots.txt`, and `sitemap.xml`.

All fonts are local; there are no third-party font requests. The static site renders without the backend and makes no API request until one is configured. For a split deployment, set the full API origin and add the site origin to the backend's `CORS_ORIGINS`. The FastAPI service remains a separate, undeployed deployable.

## Quality checks

Current verification:

```text
html-validate         7 pages, 0 errors
axe-core              home + 4 case files + résumé + 404, desktop & mobile, 0 violations
Chromium integration  11/11 checks
Responsive            320 / 390 / 768 / 1024 / 1440, 0 horizontal overflow
Lighthouse (mobile)   Performance 98, Accessibility 100, Best Practices 100, SEO 100
CLS                   0
Backend               pytest 72 collected (71 passed, 1 skipped)
PDF                   1 page, selectable text, verified content
```

The Chromium suite covers live API patch, case navigation and telemetry, inquiry `201`, `422`, `429`, network failure, project `503` fallback, the no-API static path, no-JS behavior, case-file structure, and the résumé/mobile-nav checks. The Playwright scripts live outside the repository under the local QA workspace.

## Content integrity

- Public repositories: [Summra-AI](https://github.com/codeb8624-hash/Summra-AI) and [SVM-school-management-system](https://github.com/codeb8624-hash/SVM-school-management-system).
- GCET and Hariom are private case studies. Do not invent public URLs or live demos for them.
- Do not claim automated tests, production uptime, customers, certifications, or metrics that cannot be shown.
- Keep project descriptions aligned with what the repositories and case files can actually demonstrate.
- Summra has no supplied app screenshot; its lead figure is a labeled architecture reconstruction.
- The SVM image is a sanitized crop of a generic admin panel from the public showcase video; no school branding or personal data is visible.

## Contact

- Email: kadiyayug3110@gmail.com
- GitHub: https://github.com/codeb8624-hash
- Location: Anand, Gujarat, India
- LinkedIn: pending verified URL
