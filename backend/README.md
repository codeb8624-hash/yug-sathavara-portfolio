# Portfolio API

Modular FastAPI backend for Yug Sathavara's portfolio. It serves truthful project data, accepts validated inquiries, exposes a JWT-protected admin workflow, and records privacy-safe telemetry and audit trails.

> The frontend in the repository root is API-aware: when `window.PORTFOLIO_API_BASE` is configured and the API is reachable, it loads projects, submits inquiries, and records views. Without a configured base, or when the API is unreachable, it makes no unnecessary request and falls back to built-in project cards and a prefilled email draft. The backend has not been deployed. There are no live demo URLs for the portfolio projects.

## Stack

- Python 3.11+ (verified locally on Python 3.14.7)
- FastAPI, Pydantic v2, SQLAlchemy 2.0
- XAMPP MariaDB/MySQL at `127.0.0.1:3307` by default through PyMySQL
- SQLite fallback for isolated tests; PostgreSQL supported through `DATABASE_URL`
- PyJWT (HS256), PBKDF2-HMAC-SHA256 password hashing
- pytest + FastAPI `TestClient`

## Layout

```text
backend/
├── app/
│   ├── main.py                 App factory, lifespan, middleware, error handling
│   ├── core/
│   │   ├── config.py           Environment-driven settings and fail-fast validation
│   │   ├── database.py         Engine, pooling, sessions, SQLite FK enforcement, get_db
│   │   ├── middleware.py       Security headers and request IDs
│   │   ├── rate_limit.py       In-process sliding-window limiter
│   │   └── security.py         Password hashing, JWTs, HMAC privacy hashes
│   ├── models/                 Project, Inquiry, User, AuditLog, ProjectView
│   ├── schemas/                Strict Pydantic v2 request/response schemas
│   ├── repositories/           Parameterized SQLAlchemy persistence helpers
│   ├── services/               Auth, projects, inquiries, telemetry, seed, audit
│   └── api/
│       ├── deps.py             DB, JWT auth, admin RBAC, rate-limit dependencies
│       └── v1/                 health, projects, inquiries, auth, telemetry
├── tests/                      API, auth, admin, telemetry, database, security suites
├── .env.example
├── requirements.txt
└── pytest.ini
```

## Setup

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

### Database — XAMPP MySQL on port 3307

The default `DATABASE_URL` is:

```text
mysql+pymysql://root:@127.0.0.1:3307/portfolio_db
```

1. Start **MySQL** in the XAMPP Control Panel (XAMPP's `my.ini` must use port `3307`), or run `C:\xampp\mysql_start.bat`.
2. Create the database once:

```powershell
C:\xampp\mysql\bin\mysql.exe -h 127.0.0.1 -P 3307 -u root -e "CREATE DATABASE IF NOT EXISTS portfolio_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

3. Verify the login used by the URL:

```powershell
C:\xampp\mysql\bin\mysql.exe -h 127.0.0.1 -P 3307 -u root -e "SELECT VERSION();"
```

Stock XAMPP uses `root` with an empty password. If your root account has a password, percent-encode it in `DATABASE_URL` (for example `root:p%40ss@127.0.0.1:3307/portfolio_db`) and keep `.env` out of version control.

`pool_pre_ping=True` and `pool_recycle=1800` keep pooled connections healthy; MySQL connects time out after 5 seconds instead of hanging when XAMPP is stopped. Tables are created and seed data is inserted at startup.

**SQLite fallback for isolated tests:** the pytest suite always passes its own temporary `sqlite:///...` URL, so it never touches XAMPP data. To run the app against SQLite manually, set `DATABASE_URL=sqlite:///./portfolio.db` in `.env`.

Generate a signing key and paste it into `JWT_SECRET_KEY`:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

To create the admin account, uncomment and set both `ADMIN_EMAIL` and `ADMIN_PASSWORD`. The password must be 12–256 characters and is stored only as a PBKDF2 hash. Startup fails fast if the JWT secret is missing/too short, the admin pair is incomplete, or a production configuration is insecure.

Run the API:

```powershell
uvicorn app.main:app --reload
```

Interactive docs are available at `http://127.0.0.1:8000/docs` in development. They are disabled when `ENVIRONMENT=production`.

## API

| Method | Path | Access | Notes |
| --- | --- | --- | --- |
| `GET` | `/api/v1/health` | Public | Database connectivity and version |
| `GET` | `/api/v1/projects` | Public | `?category=ai\|erp\|web`, `?visibility=public\|private` |
| `GET` | `/api/v1/projects/{slug}` | Public | Single project by stable slug |
| `POST` | `/api/v1/inquiries` | Public | Validated, rate-limited inquiry intake |
| `POST` | `/api/v1/auth/login` | Public | Access JWT + `HttpOnly` refresh cookie |
| `POST` | `/api/v1/auth/refresh` | Cookie | Rotates the refresh cookie and issues a new access token |
| `POST` | `/api/v1/auth/logout` | Public | Clears the refresh cookie |
| `GET` | `/api/v1/inquiries` | Admin | Paginated inquiry inbox |
| `POST` | `/api/v1/projects` | Admin | Create a project |
| `PATCH` | `/api/v1/projects/{id}` | Admin | Update a project |
| `DELETE` | `/api/v1/projects/{id}` | Admin | Delete a project and its view records |
| `POST` | `/api/v1/telemetry/view` | Public | One counted view per project/day/visitor hash |

`Retry-After` is exposed through CORS so the frontend can honor inquiry rate limits. The default development CORS allow-list includes `http://127.0.0.1:8123` and `http://localhost:8123`, matching the documented static preview.

### Frontend integration

The frontend resolves its API base as follows:

1. `window.PORTFOLIO_API_BASE`, when set before the main inline script. A bare origin gets `/api/v1` appended; an `/api` ending gets `/v1`; an existing `/api/v1` path is preserved. Root-relative (`/api/v1`), `http:`, and `https:` values are accepted; malformed or ambiguous values disable API access.
2. If no base is configured, API access stays disabled. The page makes no `/api/v1` request, uses the built-in project cards, and turns the composer into a prefilled email flow. For same-origin API hosting, set `window.PORTFOLIO_API_BASE = '/api/v1'`.

Integration behavior:

- `GET /api/v1/projects` is fetched once on load with `cache: 'no-store'` and an 8-second timeout. Records are validated, sorted by `display_order`, merged with curated modal copy by slug, and rendered with `createElement`/`textContent`. The static cards remain in the HTML as the no-JS/offline fallback; if the request fails, they stay in place.
- Category and visibility filters run after rendering and preserve the user's selection, and keyboard focus, across an in-flight request.
- `POST /api/v1/telemetry/view` fires once per project slug per page load, only after a successful project fetch; failures are silent.
- `POST /api/v1/inquiries` sends only `name`, `email`, and `message`. The button enters a busy state, is disabled during the request and any `429` cooldown, and `422` locators are mapped back to the matching fields.
- `422`, `429`, non-2xx, timeout, and network failures render a status message with a prefilled `mailto:` fallback; submitted values are preserved unless the API returns `201`.
- With no API base, the composer hint changes to “Prepares a prefilled email draft to my inbox.”, the button reads “Compose Email Brief →”, and submission shows the prefilled email link without making an API request.

### Auth flow

1. `POST /api/v1/auth/login` returns a 15-minute access JWT in JSON and a 7-day refresh JWT in a host-only cookie:
   `HttpOnly`, `SameSite=Strict`, `Path=/api/v1/auth`, and `Secure` in production.
2. Send the access token as `Authorization: Bearer <token>`.
3. `POST /api/v1/auth/refresh` reads the cookie, validates that it is a refresh token, and rotates both tokens.
4. Missing, malformed, expired, tampered, wrong-type, or role-stale tokens return `401`; non-admin access to protected routes returns `403`.

## Seed data

Startup inserts missing rows only; existing project/admin records are never overwritten.

| Slug | Visibility | Repository |
| --- | --- | --- |
| `summra-ai` | Public | `https://github.com/codeb8624-hash/Summra-AI` |
| `svm-school-management-system` | Public | `https://github.com/codeb8624-hash/SVM-school-management-system` |
| `gcet-event-management-system` | Private | `null` — “Request Walkthrough” only |
| `hariom-machinery-erp` | Private | `null` — “Request Walkthrough” only |

Summra is described as a Kotlin Android client plus a Python/FastAPI RAG service using ChromaDB and OpenRouter. SVM is described as a PHP/MySQL/JavaScript ERP covering Admin, Teacher, Student, and Parent roles. No live demo URLs are seeded.

## Security controls

- **Passwords:** PBKDF2-HMAC-SHA256, 600,000 iterations by default; constant-time comparison; dummy-hash verification for unknown accounts to equalize timing.
- **JWT:** HS256 only, explicit type claim, expiry/issued-at validation, database role and active-state checks, and a minimum 32-character secret enforced at startup.
- **Cookies:** `HttpOnly`, `SameSite=Strict`, host-only, path-scoped refresh cookie. Production requires `Secure`.
- **RBAC:** Active-admin checks on project mutations and the inquiry inbox.
- **Rate limits:** Login and inquiry routes return `429` with `Retry-After`. Keys are HMAC hashes of the client address; `X-Forwarded-For` is deliberately not trusted.
- **CORS:** Explicit origin allow-list; wildcard origins fail configuration validation.
- **Headers:** `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, CSP, Permissions-Policy, COOP/CORP, no-store on API responses, and HSTS in production.
- **Validation:** Strict Pydantic schemas reject privilege/counter mass assignment. Validation errors are sanitized so submitted passwords or markup are not echoed.
- **Data access:** SQLAlchemy ORM only; no string-concatenated SQL. The only raw SQL is the static `SELECT 1` health probe and SQLite foreign-key pragma.
- **Privacy:** Telemetry stores only a keyed 64-character visitor hash with a per-project/day uniqueness constraint. Raw IP addresses and user agents are never stored or audited. Audit entries contain actor IDs, action names, target IDs, and sanitized details.

## Tests

```powershell
cd backend
python -m pytest -v
```

Current local result: **72 passed** on Python 3.14.7. Coverage includes health, project filters, inquiry validation, idempotent seeding, login/refresh, `401`/`403`, admin CRUD, audit logs, daily telemetry deduplication, XSS/SQLi inputs, malformed/expired/tampered/`alg=none` JWTs, token-type confusion, brute-force/spam `429`s, CORS (including exposed `Retry-After`), security headers, mass assignment, sanitized validation errors, live XAMPP MySQL connectivity, table creation, pooling, and sanitized database-failure `503`s.

Browser integration was verified separately in Chromium against the live API and static server: project rendering, category/visibility filters, modal telemetry, inquiry `201`/`422`/`429`/network paths, `503` project fallback, no-JS/print layouts, zero console errors, and no broken internal anchors all passed (12/12 integration checks plus 5/5 race checks). The static-only path also passed 2/2 checks with zero API requests, zero console/page errors, and the email-composer fallback.

## Production notes

- Set `ENVIRONMENT=production`, `REFRESH_COOKIE_SECURE=true`, HTTPS-only `CORS_ORIGINS`, and strong generated secrets.
- XAMPP MySQL on port `3307` is the local default. Use PostgreSQL (or a managed MySQL instance) with migrations (e.g., Alembic) before evolving production schemas; `create_all` is startup convenience, not a migration strategy.
- The live database test uses the throwaway `portfolio_db_test` schema and drops it afterwards. It skips only when `127.0.0.1:3307` is unreachable; start XAMPP MySQL before running the full suite if you want that integration test to execute.
- The rate limiter is **per process**. Use a shared store such as Redis for multi-instance deployments. It currently keys on the direct socket peer; behind a reverse proxy, add trusted-proxy handling before relying on per-client limits.
- Keep the backend seed, fallback project cards, and curated `projectDetails` synchronized. The API is the runtime source of truth when configured and reachable; the static cards must match it for no-JS, unconfigured, and offline visitors.
- Do not add unverified repository or demo URLs. Private projects must remain `repo_url = null`.
