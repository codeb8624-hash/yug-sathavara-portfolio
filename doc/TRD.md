# Technical Requirements Document (TRD) — Portfolio & Backend Architecture

## 1. System Overview
The repository ships an API-aware, progressive-enhanced **HTML/CSS/JavaScript frontend** and a modular **Python FastAPI backend** in `backend/`. The backend serves truthful project data, accepts validated inquiries, enforces admin access control, records audit trails, and captures privacy-safe view telemetry. The frontend consumes the public project, inquiry, and telemetry endpoints when `window.PORTFOLIO_API_BASE` is configured and the API is reachable. With no configured base, or on failure, it preserves its static project ledger, email composer, no-JS layout, and print layout without issuing a doomed API request. The backend has not been deployed.

## 2. Frontend Technical Specification
- **Markup & Styling**: Semantic HTML5 (`<header>`, `<main>`, `<section>`, `<footer>`, `<article>`, `<nav>`) styled with locally compiled Tailwind CSS (`styles.css`). Shared component CSS for the home page, case files, résumé, and 404 lives in `tailwind.input.css`; a subtle Swiss architectural grid is a static CSS background.
- **Typography**: `Space Grotesk` (display), `Plus Jakarta Sans` (body), and `JetBrains Mono` (technical metadata) are self-hosted as latin variable WOFF2 in `assets/fonts/`, preloaded with `font-display: swap`. The site makes no third-party font requests.
- **Styling Build**: Tailwind source lives in `tailwind.input.css`; tokens live in `tailwind.config.js`. Rebuild with `npx tailwindcss@3.4.17 -c tailwind.config.js -i tailwind.input.css -o styles.css --minify`. The generated `styles.css` is committed so deployment requires no build step.
- **Progressive Enhancement**:
  - Set `document.documentElement.classList.add('js')` early in `<head>`; gate hidden animation states behind `.js` and include a `<noscript>` fallback and `@media print` overrides.
  - Guard `IntersectionObserver` with a fallback so elements reveal reliably across browsers.
- **State & Interaction Rules**:
  - **Project Ledger**: Four curated rows are patched in place by slug after a successful API fetch. Text fields, stack, visibility, and action links are updated through `data-field` hooks; rows are never replaced, so reading order and keyboard focus are preserved. Private projects never receive a repository or demo URL.
  - **Dedicated Case Files**: Each row links to `work/<slug>.html`. Case pages share `styles.css`, `site.js`, and `case-study.js`, and use a sticky table of contents with scrollspy at `lg`.
  - **Mobile Navigation**: A disclosure drawer uses `aria-expanded`/`aria-controls`, an accurate open/close label, outside-click and `Escape` close, and focus return to the trigger.
  - **Motion**: Masked hero lines, one-time reveals, and tactile hover shifts only. Honor `@media (prefers-reduced-motion: reduce)` by disabling animation, smooth scrolling, and repeated motion. Use native cursors only; no custom cursor layer or scroll-jacking.
  - **Clipboard**: Await `navigator.clipboard.writeText()` and only transition to a copied state on resolved success; otherwise handle fallback gracefully without false success messages.
  - **XSS Safety**: Build dynamic text and links via `textContent` and validated URLs rather than interpolating strings into `innerHTML`.

- **API Integration**:
  - **Base URL**: API access is opt-in through `window.PORTFOLIO_API_BASE`. Accept root-relative (`/api/v1`), `http:`, and `https:` values; reject empty, malformed, protocol-relative, query-bearing, and hash-bearing values. Normalize a bare origin by appending `/api/v1`, an `/api` ending by appending `/v1`, and preserve an explicit `/api/vN` path. If no base is configured, make no API request and use the built-in fallback. Same-origin hosting is supported by setting the value to `/api/v1`.
  - **Projects**: Fetch `GET /api/v1/projects` once on load with an 8-second abort timeout and `cache: 'no-store'`. Reject non-2xx responses and malformed payloads, validate each record's slug/title/summary/category/visibility/stack, sort by `display_order`, and patch the matching static row by slug. On any failure, retain the static rows and announce the fallback through a visually hidden `role="status"` region.
  - **Case actions**: The case-study link and any public repository link are present in the static markup. API data may update visible text and a validated public repo URL; private rows keep “Request walkthrough” and never receive a repo or demo URL.
  - **Telemetry**: On a case-link click, after a successful project fetch, `POST /api/v1/telemetry/view` with `{project_slug}` at most once per slug per page load. Telemetry failures are silent and never block navigation.
  - **Inquiries**: When an API base is configured, submit JSON containing only `name`, `email`, and `message` to `POST /api/v1/inquiries`. Disable the submit control and set `aria-busy` while the request is pending, preventing duplicate posts. A `201` resets the form and shows the receipt. A `422` maps sanitized FastAPI locators to fields with `aria-invalid`. A `429` honors `Retry-After`, starts a visible cooldown, and offers the email fallback. Non-2xx, timeout, and network failures preserve values and offer a prefilled `mailto:` draft. With no API base, the composer advertises and prepares the email draft without making a request.

## 3. Backend Technical Specification (FastAPI)

### 3.1 Directory Layout
```text
backend/
├── app/
│   ├── main.py                 App factory, lifespan, CORS, sanitized errors
│   ├── core/
│   │   ├── config.py           Environment settings, fail-fast validation
│   │   ├── database.py         Engine, sessions, SQLite foreign-key pragma
│   │   ├── middleware.py       Request IDs and security headers
│   │   ├── rate_limit.py       In-process sliding-window limiter
│   │   └── security.py         PBKDF2, JWT, HMAC privacy hashes
│   ├── models/                 Project, Inquiry, User, AuditLog, ProjectView
│   ├── schemas/                Strict Pydantic v2 request/response schemas
│   ├── repositories/           Parameterized SQLAlchemy persistence helpers
│   ├── services/               Auth, projects, inquiries, telemetry, seed, audit
│   └── api/
│       ├── deps.py             DB, JWT auth, admin RBAC, rate limits
│       └── v1/                 health, projects, inquiries, auth, telemetry
├── tests/                      API, auth, admin, telemetry, security suites
├── .env.example
├── requirements.txt
└── pytest.ini
```

### 3.2 Data Models & Validation
- **Project**: `id`, `slug`, `title`, `summary`, `description`, `category` (`ai` | `erp` | `web`), `visibility` (`public` | `private`), `stack` (JSON list), nullable `repo_url`/`demo_url`, `featured`, `display_order`, `view_count`, timestamps. Private projects keep `repo_url = NULL`.
- **Inquiry**: `id`, `name`, `email`, `company` (optional), `message`, nullable `project_id` (`ON DELETE SET NULL`), `status` (`new` | `read` | `archived`), `created_at`.
- **User**: `id`, unique `email`, `password_hash`, `role` (`admin` | `user`), `is_active`, `created_at`, `last_login_at`.
- **AuditLog**: `id`, nullable `actor_user_id`, `action`, `target_type`, `target_id`, `details` (JSON), `request_id`, `created_at`.
- **ProjectView**: `id`, `project_id` (`ON DELETE CASCADE`), 64-character HMAC `visitor_hash`, `viewed_on` date, `created_at`; unique per `(project_id, visitor_hash, viewed_on)`.
- **Validation**: Strict Pydantic v2 schemas reject unknown fields; length, email, URL, slug, and enum constraints are enforced. Privilege, role, status, and counter fields cannot be mass-assigned.

### 3.3 Authentication, Security & Operations
- **Auth**: PBKDF2-HMAC-SHA256 password hashing (600,000 iterations by default) with constant-time verification and a dummy-hash path for unknown accounts. Short-lived HS256 access JWT in JSON plus a rotating refresh JWT in an `HttpOnly`, `SameSite=Strict`, path-scoped cookie (`Secure` in production). Tokens carry explicit type/role claims; refresh tokens cannot act as access tokens.
- **RBAC**: Active-admin checks on project create/update/delete and the inquiry inbox; missing credentials return `401`, non-admin access returns `403`.
- **Middleware & Headers**: Explicit CORS allow-list (wildcards rejected at startup), `Retry-After` exposed for browser rate-limit handling, rate limits on login/inquiry/telemetry keyed by HMAC of the direct socket peer (`X-Forwarded-For` is not trusted), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, CSP, COOP/CORP, no-store API caching, and HSTS in production.
- **Error Handling**: Validation errors are sanitized so submitted passwords, emails, and markup are not echoed back.
- **Database**: SQLAlchemy ORM with parameterized queries; XAMPP MariaDB/MySQL at `127.0.0.1:3307` is the default through PyMySQL, with `pool_pre_ping=True` and `pool_recycle=1800`. SQLite remains available for isolated tests and PostgreSQL via `DATABASE_URL`. Startup uses `create_all` plus idempotent seeding; Alembic migrations are recommended before production schema evolution.
- **Seed Data**: Four truthful projects and an optional environment-driven admin. Existing rows are never overwritten, and a non-admin account is never promoted.
- **Rate Limiter**: Per-process memory store; multi-instance deployments need a shared store such as Redis.

## 4. Testing & Verification Strategy
- Backend verification: **71 passed, 1 skipped** (72 collected) covering health, project listing and filters, inquiry validation and rate limiting, idempotent seeding, login/refresh rotation, `401`/`403` RBAC, audited admin CRUD, telemetry deduplication, XSS/SQLi inputs, malformed/expired/tampered/`alg=none` JWTs, token-type confusion, CORS (including exposed `Retry-After`), security headers, mass assignment, sanitized validation errors, live MySQL connectivity/table creation on port `3307`, pooling, and sanitized database-failure responses. The skip is the optional live MySQL test when XAMPP is unavailable.
- Frontend checks: `npx html-validate` on all seven pages, axe WCAG A/AA scans on every page at desktop and mobile, and Chromium integration checks against the live API and static server. The integration suite (11/11) covers the live API patch, case navigation plus telemetry, inquiry `201`/`422`/`429`/network paths, project `503` fallback, the no-API static path, no-JS, case-file structure and truthful links, and the résumé/mobile-nav checks. Responsive checks at 320/390/768/1024/1440 show zero horizontal document overflow, and Lighthouse mobile scores 98/100/100/100 with CLS 0. Case pages, the résumé PDF, print, reduced motion, and all local links/assets were inspected separately.
- Backend deployment and a publicly hosted API remain future work and are not claimed as complete. The static deployment uses its built-in project ledger and makes no API request until an API base is configured.
- Lighthouse reference runs (mobile, static fallback): Performance 95–97, Accessibility 100, Best Practices 100, SEO 100, with zero console errors.
