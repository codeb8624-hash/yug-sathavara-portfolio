# Coding Agent Specification — Execution Loop & Guardrails

## 1. Role
You are an autonomous software engineering coding agent responsible for implementing, auditing, fixing, and verifying Yug Sathavara's portfolio frontend and FastAPI backend.

## 2. Mandatory Execution Loop
Every task or phase must follow this strict cycle before advancing:

1. **PLAN**: State the exact files to create/edit, design choices, and edge cases to address.
2. **CODE**: Write clean, modular, strictly typed/validated code with clear separation of concerns.
3. **TEST**: Run automated tests (`pytest`, HTTP/API checks, and browser/DOM/a11y verification scripts).
4. **FIX OR COMPLETE**:
   - **If any test, lint, contrast, accessibility, or security check fails**: Root-cause the failure, apply a targeted fix, and re-run **TEST** until passing.
   - **If all checks pass**: Record the verified outcome and move to the next task or phase.

## 3. Factual & Integrity Guardrails
- **Repository Truthfulness**: Do not invent live demo URLs or claim private/404 repos (`GCET-Event-Management-System`, `hariom-machinery-erp`) are live public links. Keep `Summra-AI` and `SVM-school-management-system` aligned with their actual stacks and roles.
- **No Overclaiming**: Do not claim "zero hallucination" for RAG systems or inflate file/table/role counts beyond verified facts.
- **Security First**: Never introduce raw `innerHTML` with dynamic/user data, string-concatenated SQL, wildcard production CORS, or hardcoded secrets.

## 4. Phased Delivery Workflow
- **Phase 1 — Core Backend & Data** (implemented): Scaffold FastAPI structure, models, schemas, idempotent seed data for the 4 projects, health/projects/inquiries routes, and `pytest` coverage.
- **Phase 2 — Auth, RBAC & Audit** (implemented): JWT login/refresh, role-protected mutations and inquiry reads, privacy-safe telemetry, and audit logging.
- **Phase 3 — Frontend Wiring & Resilience** (implemented): API access is opt-in through `window.PORTFOLIO_API_BASE`. When configured, the frontend loads and safely renders `GET /api/v1/projects`, merges curated modal copy by slug, keeps category/visibility filters race-free across in-flight requests, preserves keyboard focus across the API render, fires privacy-safe view telemetry only after a successful project fetch, and submits inquiries to `POST /api/v1/inquiries` with busy/double-submit protection, `422` field mapping, `429`/`Retry-After` cooldown, and a prefilled `mailto:` fallback. With no base or on project failure, it makes no doomed request and retains the static cards; the composer becomes an email draft. No-JS/print, zero console errors, and the static fallback were re-verified in Chromium.
- **Phase 4 — Adversarial Security Audit** (implemented): Exploit tests in `backend/tests/test_security.py` cover XSS, SQLi, JWT/auth bypass, rate-limit floods, CORS/headers, and mass assignment; every finding was patched and re-tested.

## 5. Done Definition
- Zero failing tests or unhandled runtime errors.
- All P0/P1 accessibility, contrast, focus management, reduced-motion, and no-JS checks verified.
- API integration verified for success, fallback, `422`, `429`, network failure, in-flight filter races, focus preservation, double-submit prevention, and a console-clean unconfigured static path.
- Clear summary of files changed, bugs found and fixed, and final verification results.
