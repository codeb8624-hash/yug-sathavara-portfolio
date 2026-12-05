# Product Requirements Document (PRD) — Yug Sathavara Portfolio & Backend

## 1. Purpose & Product Vision
This document defines the product requirements for **Yug Sathavara's Full-Stack & Backend Systems Portfolio** and its **FastAPI backend service**. The repository ships the progressive, API-aware frontend and the backend implementation in `backend/`. When `window.PORTFOLIO_API_BASE` is configured and the API is reachable, the frontend renders backend project data, submits inquiries, and records privacy-safe views; with no configured base, or on failure, static cards, no-JS/print layouts, and a prefilled email composer keep the site usable without doomed API requests. The backend is not deployed. The platform presents Yug's engineering background, verified repositories, internship experience, technical stack, and contact channels with high editorial craft, accessibility, and honest representation of project availability (none of the referenced projects currently has a live deployed demo).

## 2. Target Audience & User Personas
- **Technical Recruiters & Hiring Managers**: Evaluating full-stack, backend (Python/FastAPI), relational database (MySQL/SQLite), RAG/AI, and Android (Java/Kotlin) capabilities for junior/fresher roles.
- **Engineering Leads & Reviewers**: Inspecting project scope, architectural choices, repository links, and honest boundaries between public code and private academic/client work.
- **Portfolio Owner (Yug Sathavara)**: Maintaining accurate project details, managing inquiries, and using the platform as a launchpad into real-world backend engineering projects.

## 3. Scope & Core Features

### 3.1 Portfolio Frontend (`index.html`)
- **Hero & Positioning**: Clear introduction highlighting Python, FastAPI, RAG pipelines, PHP/MySQL systems, and Android (Java & Kotlin) development, alongside GCET Diploma in Information Technology (CGPA 8.31 / 10) context.
- **Selected Work Ledger (`#projectsGrid`)**:
  - When an API base is configured, loads `GET /api/v1/projects` on page load and renders the returned projects safely, replacing the server-rendered cards while preserving the same visual system. With no API base, it makes no request and keeps the static cards. Static cards remain the no-JS/offline fallback and mirror the seeded data.
  - Showcases the 4 core systems accurately without dead `404` links or unverified claims:
    1. **Summra AI**: Kotlin Android client + Python FastAPI RAG backend using ChromaDB, sentence-transformers, and OpenRouter API (public repo: `https://github.com/codeb8624-hash/Summra-AI`).
    2. **SVM School Management System**: Multi-role PHP/MySQL/JavaScript portal covering Admin, Teacher, Student, and Parent roles (public repo: `https://github.com/codeb8624-hash/SVM-school-management-system`).
    3. **GCET Event Management System**: Private academic build for GH Patel College of Engineering & Technology; links to `#contact` ("Request walkthrough") rather than a `404` URL.
    4. **Hariom Machinery ERP**: Private client build for industrial machinery inventory, orders, and billing; links to `#contact` ("Request walkthrough") rather than a `404` URL.
- **Filtering & Architecture Modal**:
  - Filter buttons (`All`, `Enterprise ERP`, `AI & RAG`, `Web Systems`) plus repository-visibility filters (`Public Repos`, `Private Studies`) with race-free state updates, active-tab hover contrast preservation, `role="group"`, and `aria-pressed`. Selections survive an in-flight project request.
  - Native `<dialog>` opened with `showModal()` (implicit dialog role and modal state, labelled by the project title and described by the problem statement) displaying project summaries, engineering highlights, and stack tags using safe DOM/text rendering (`textContent`), with keyboard focus trapping, `Escape` dismissal, focus restoration, body scroll lock, and `max-h-[90vh] overflow-y-auto`.
- **Experience, Education & Technical Stack**:
  - Documents the **AppCrown Infotech** (Surat) Android & Backend Developer Intern experience (Java, Android Studio, REST API integration, SQLite CRUD, debugging/stability improvements), **GCET** academic credentials, **Cisco Networking Academy Python Essentials 1**, and categorized skills. Wording reflects hands-on development exposure without unverified production claims.
- **Contact & Footer**:
  - Quick-dispatch composer that, when an API base is configured, posts only `name`, `email`, and `message` to `POST /api/v1/inquiries`, disables the submit control and sets `aria-busy` while sending, prevents double submission, maps `422` validation errors back to fields, honors `429`/`Retry-After` with a cooldown, and offers a prefilled `mailto:` draft on network/API failure. Successful submissions show a receipt and reset the form.
  - With no API base, the composer makes no request, says it prepares a prefilled email draft, and produces a `mailto:` link on submission.
  - Direct email (`kadiyayug3110@gmail.com`) copy action with accurate success/failure/fallback feedback and `role="status"`, direct `tel:+919586170176` link, GitHub link, and dynamic copyright year.

### 3.2 Backend Service (FastAPI, Implemented in `backend/`)
- **Health & Project API**: `GET /api/v1/health`, `GET /api/v1/projects` with validated `category` and `visibility` filters, and `GET /api/v1/projects/{slug}`.
- **Inquiry & Admin Workflows**: `POST /api/v1/inquiries` with strict validation and rate limiting; JWT-protected project CRUD and an admin-only inquiry inbox; audit logging for admin mutations and failed logins.
- **Authentication**: Short-lived access JWTs plus a rotating `HttpOnly`, `SameSite=Strict` refresh cookie; active-admin RBAC on protected routes.
- **Privacy-Safe Telemetry**: `POST /api/v1/telemetry/view` records at most one view per project/day using a keyed visitor hash. Raw IP addresses and user agents are never stored.
- **Operations**: Idempotent startup seeding for the four truthful projects and an optional environment-driven admin, XAMPP MariaDB/MySQL on port `3307` by default via PyMySQL (SQLite fallback for isolated tests, PostgreSQL configurable), explicit CORS, security headers, and sanitized validation errors.

## 4. Non-Functional Requirements
- **Honesty & Credibility**: Never present private/404 repositories as live public code, never claim live hosted demos when none exist, and state exact capabilities without exaggeration.
- **Resilience (No-JS, Offline & Print)**: Content must remain visible when JavaScript is disabled or fails (`.js` progressive enhancement + `<noscript>` fallback), when no API base is configured (no attempted request, static projects, email composer), when the configured API is unreachable (static projects and email fallback), and in print layouts.
- **Accessibility (WCAG AA & 2.2.2)**: High text contrast (`>= 4.5:1` for small text and controls), skip link, visible `:focus-visible` outlines, `>= 44px` interactive targets where applicable, `prefers-reduced-motion` support, and a keyboard/touch Pause/Play toggle for the marquee.
- **Security**: Safe DOM rendering (no untrusted `innerHTML`), parameterized ORM queries, strict Pydantic validation, PBKDF2 password hashing, short-lived JWTs with type/role checks, explicit CORS, rate limiting, security headers, and privacy-safe telemetry/audit records.

## 5. Out of Scope (Current Version)
- Claiming live production hosting for any of the four featured projects.
- Storing raw visitor PII in telemetry logs.
- Complex multi-tenant billing or third-party enterprise SaaS integrations beyond scoped portfolio/workflow needs.
- A deployed backend environment or publicly hosted API URL. Until one is configured, the production frontend uses its built-in project cards and the email fallback.
