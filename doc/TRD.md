# Technical Requirements Document (TRD) — Portfolio & Backend Architecture

## 1. System Overview
The repository ships an API-aware, progressive-enhanced **HTML/CSS/JavaScript frontend** and a modular **Python FastAPI backend** in `backend/`. The backend serves truthful project data, accepts validated inquiries, enforces admin access control, records audit trails, and captures privacy-safe view telemetry. The frontend consumes the public project, inquiry, and telemetry endpoints when `window.PORTFOLIO_API_BASE` is configured and the API is reachable. With no configured base, or on failure, it preserves its static cards, email composer, no-JS layout, and print layout without issuing a doomed API request. The backend has not been deployed.

## 2. Frontend Technical Specification
- **Markup & Styling**: Semantic HTML5 (`<header>`, `<main>`, `<section>`, `<footer>`, `<article>`, `<nav>`) styled with locally compiled Tailwind CSS (`styles.css`) plus inline component CSS in `index.html`, with a subtle Swiss architectural grid executed as a static CSS background.
- **Typography**: `Space Grotesk` (display), `Plus Jakarta Sans` (body), and `JetBrains Mono` (technical metadata) loaded with preconnect/font fallbacks and reduced-motion rules.
- **Styling Build**: Tailwind source lives in `tailwind.input.css`; tokens live in `tailwind.config.js`. Rebuild with `npx tailwindcss@3.4.17 -c tailwind.config.js -i tailwind.input.css -o styles.css --minify`. The generated `styles.css` is committed so deployment requires no build step.
- **Progressive Enhancement**:
  - Set `document.documentElement.classList.add('js')` early in `<head>`; gate hidden animation states behind `.js` and include a `<noscript>` fallback and `@media print` overrides.
  - Guard `IntersectionObserver` with a fallback so elements reveal reliably across browsers.
- **State & Interaction Rules**:
  - **Filtering**: Cancel or ignore stale pending timers per card/filter so rapid filter transitions (e.g., `ERP` -> `All`) always reflect the latest active filter. Category and repository-visibility state combine into one filter pass, and a selection made while the project request is in flight survives the subsequent render. Keep active filter styling consistent on `:hover`.
  - **Modal Dialog**: Use a native `<dialog>` opened with `showModal()`; autofocus the close control, explicitly cycle `Tab` / `Shift+Tab` within the dialog's focusable elements, lock page scroll while open, close on `Escape` or the dialog's close controls, and rely on the browser's native focus restoration to the trigger.
  - **Marquee & Motion**: Provide a Pause/Play button (`aria-pressed`) for the ticker strip, pause on hover/focus, and honor `@media (prefers-reduced-motion: reduce)` by disabling/halting continuous animations. Use native cursors only; no custom cursor layer.
  - **Clipboard**: Await `navigator.clipboard.writeText()` and only transition to a copied state on resolved success; otherwise handle fallback gracefully without false success messages.
  - **XSS Safety**: Build dynamic list items, cards, badges, and status links via `document.createElement` and `textContent` rather than interpolating strings into `innerHTML`.

- **API Integration**:
  - **Base URL**: API access is opt-in through `window.PORTFOLIO_API_BASE`. Accept root-relative (`/api/v1`), `http:`, and `https:` values; reject empty, malformed, protocol-relative, query-bearing, and hash-bearing values. Normalize a bare origin by appending `/api/v1`, an `/api` ending by appending `/v1`, and preserve an explicit `/api/vN` path. If no base is configured, make no API request and use the built-in fallback. Same-origin hosting is supported by setting the value to `/api/v1`.
  - **Projects**: Fetch `GET /api/v1/projects` once on load with an 8-second abort timeout and `cache: 'no-store'`. Reject non-2xx responses and malformed payloads, validate each record's slug/title/summary/category/visibility/stack, sort by `display_order`, and render cards with safe DOM APIs. On any failure, retain the server-rendered static cards and announce the fallback through a visually hidden `role="status"` region. Preserve keyboard focus on the matching project control when the API render replaces a focused fallback card.
  - **Modal data**: Merge API records with curated modal copy by known slug; unknown projects derive problem/highlights from API fields. Private projects never receive a repository or demo URL.
  - **Telemetry**: After a successful project fetch, `POST /api/v1/telemetry/view` with `{project_slug}` at most once per slug per page load when a modal opens. Queue requests made while the project fetch is pending; drop them on fallback. Telemetry failures are silent.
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
- Backend verification: **72 passing pytest tests** covering health, project listing/filtering, inquiry validation and rate limiting, idempotent seeding, login/refresh rotation, `401`/`403` RBAC, audited admin CRUD, telemetry deduplication, XSS/SQLi inputs, malformed/expired/tampered/`alg=none` JWTs, token-type confusion, CORS (including exposed `Retry-After`), security headers, mass assignment, sanitized validation errors, live MySQL connectivity/table creation on port `3307`, pooling, and sanitized database-failure responses.
- Frontend checks: `npx html-validate index.html`, plus Chromium integration checks against the live API and static server. The integration suite (12/12) covers API project rendering, combined filters, modal telemetry, inquiry `201`/`422`/`429`/network paths, project `503` fallback, no-JS, print, links/labels, and console cleanliness. Race checks (5/5) cover API-base normalization, filters selected during an in-flight request, double-submit prevention, focus preservation across the API render, and active-filter hover contrast. Static-only checks (2/2) confirm zero API requests, zero console/page errors, and the email-composer fallback. Earlier browser/DOM checks cover 44px targets, zero horizontal overflow from 320–1440px, marquee/reduced-motion, clipboard feedback, and no broken local assets.
- Backend deployment and a publicly hosted API remain future work and are not claimed as complete. The static deployment continues to use its built-in project cards and makes no API request until an API base is configured.
- Lighthouse reference runs (mobile, static fallback): Performance 95–97, Accessibility 100, Best Practices 100, SEO 100, with zero console errors.
