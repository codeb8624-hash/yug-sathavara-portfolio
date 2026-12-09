# Portfolio Redesign — Audit, Implementation Plan & Completion Record

Status: **implemented and verified** (Phase 5 complete; pending final commit and optional user-supplied inputs).
Baseline commit: `89e97c1` — clean working tree at audit time.
This document preserves the original audit and plan; section 9 records the verified outcome.

## 1. Why this redesign

The current site has a strong visual system and a well-tested interaction layer, but its
information architecture still reads as a profile plus résumé sections:

- Hero → About → Projects → Experience → Skills → Contact.
- Projects are four equal cards in a 2×2 grid with no imagery.
- Case-study depth lives in a modal, not a durable page.
- There is no engineering section, no case-study URLs, no résumé, and no LinkedIn.
- Metrics and some project claims are not evidenced by the repositories.

The redesign keeps the warm-paper / charcoal / vermilion identity, the type system, the
FastAPI backend, and the accessible interaction patterns. It changes the structure to a
project-first editorial dossier.

## 2. Audit findings

### Strengths to preserve

- Semantic HTML, skip link, 44px targets, visible focus rings, reduced-motion handling,
  print and no-JS fallbacks.
- Opt-in API integration with validation, safe DOM rendering, timeout, and static fallback.
- Inquiry form with `201`/`422`/`429`/network handling and prefilled `mailto:` fallback.
- Design tokens and typography: Space Grotesk, Plus Jakarta Sans, JetBrains Mono; paper,
  surface, ink, ash, hairline, vermilion, deep vermilion, amber, sage; hard offset shadows.
- Backend security and test suite: JWT access/refresh, RBAC, audit logs, rate limits,
  privacy-safe telemetry. Baseline: 72 collected, 71 passed, 1 skipped.

### Structural problems

- No project-first entry point; About and metrics lead the page.
- No dedicated case-study pages; the modal cannot support architecture, schema, figures,
  testing, and future work.
- No screenshots or genuine visual evidence.
- No engineering section showing backend, APIs, data, auth, AI, or testing.
- No résumé action and no LinkedIn link.

### Truth issues to correct

- `11+ Role Portals` is unsupported. Verified role count is 4 (SVM) + 3 (GCET) = 7.
- GCET card lists Python, but the documented stack is PHP, MySQL, JavaScript, HTML5/CSS3,
  and role-based access control. Remove Python and fix the `Html.5` typo.
- SVM is described with Razorpay in the card, modal, backend seed, and skills. The public
  repository contains no Razorpay code or reference. Remove all Razorpay claims.
- SVM code has interpolated SQL in several endpoints and a legacy plaintext password
  fallback. Do not claim prepared statements or hardened security. Treat these as a
  documented hardening backlog in the case study.
- "Automated participation tracking" for GCET overstates the documented scope; use
  "participant status and attendance verification".
- The architecture modal duplicates facts and is harder to keep truthful than static pages.

### Verified project facts available now

| Project | Visibility | Evidence |
| --- | --- | --- |
| Summra AI | Public | Repository README: Android/Kotlin/Compose, FastAPI, ChromaDB, Room, OpenRouter GPT-4o-mini, chunking 1000/200, 384-dim embeddings, API routes, Room tables. |
| SVM School Management System | Public | Repository README + PHP source: 4 roles, attendance/results/materials/notices/fees, PHP/MySQL/AJAX, showcase video. No Razorpay; no test suite. |
| GCET Event Management System | Private | Backend seed and case-study scope: proposals, registrations, approvals, scheduling, capacity validation, participant status, attendance verification, RBAC, MySQL. No public source or UI. |
| Hariom Machinery ERP | Private | Backend seed and case-study scope: inventory, stock inward/outward, supplier/client records, orders, quotation-to-invoice billing, tabular reporting. No public source or UI. |
| CareerSetu AI | Public | Repository README + backend source: SIH foundation, FastAPI/PostgreSQL/SQLAlchemy/Alembic, JWT auth, STUDENT/PROVIDER/ADMIN roles, three tables. Recommendation engine is planned, not built. Frontend is incomplete. |

### Asset inventory

- No project screenshots in this repository.
- SVM public repository contains a 90-second showcase video with usable UI frames.
- Summra has no screenshots; Android emulator system images are not installed.
- CareerSetu frontend has no `index.html`, stylesheet, or Tailwind dependency; it is not
  runnable as a UI without changing the repository.
- GCET and Hariom have no public UI or schema.
- No résumé PDF, no LinkedIn URL, no portrait.

### Asset policy

- Use real screenshots where genuine and permission-safe.
- For SVM, use sanitized crops from the public showcase video; crop out school branding,
  names, and any personal data. Do not fake a browser or device frame.
- Where no screenshot exists, use clearly labelled architecture/workflow figures built from
  source or documented scope — never a fake UI mockup.
- Generate a print-ready résumé from verified facts; do not invent dates, employers,
  certifications, or metrics.
- CareerSetu appears as a "currently building" note, not a featured case study, until its
  UI and recommendation engine are complete.

## 3. Information architecture

### Home (`index.html`)

1. Header: Home, Work, Engineering, About, Contact + Résumé action. Mobile drawer.
2. Hero: availability, oversized name, one-sentence positioning, selected-work CTA, GitHub,
   résumé, location, live Anand time, and an index of the four projects.
3. Selected Work (`#work`): four full-width project rows with index, title, summary, stack,
   status, case-study link, and a project plate. Alternating text/figure composition.
4. Engineering (`#engineering`): API design, data modelling, auth/security, retrieval
   pipeline — each with a real snippet or diagram — plus a grouped toolkit.
5. About (`#about`): personal narrative, location, internship, education, certification,
   currently building, and a compact record table.
6. Contact (`#contact`): email, GitHub, LinkedIn (when supplied), résumé, and the existing
   inquiry form with API/email fallback.
7. Footer: sitemap, colophon, year.

### Case-study pages (`work/*.html`)

- `work/summra-ai.html`
- `work/svm-school-management-system.html`
- `work/gcet-event-management-system.html`
- `work/hariom-machinery-erp.html`

Each page uses a case-file template: title block, metadata, lead figure, sticky table of
contents, and sections for overview, problem, solution, features, architecture, technical
decisions, database design (where evidenced), screenshots/figures, constraints/challenges,
testing, and future work. Missing evidence is omitted or explicitly marked "not publicly
documented"; it is never invented.

### Résumé

- `resume.html` — print-ready HTML.
- `assets/resume/Yug-Sathavara-Resume.pdf` — generated from the HTML.
- Nav "Résumé" opens the PDF; the HTML page offers a download and print action.

## 4. Visual direction

Concept: **The System Dossier** — the site reads like a well-kept engineering case file, not
a résumé template.

- Keep the palette, fonts, 64px grid, 1px ink rules, and hard offset shadows.
- Increase whitespace and type scale; reduce the number of bordered cards.
- Replace the 2×2 card grid with a project ledger of full-width rows separated by rules.
- Use numbered figures, mono captions, and margin-style metadata on case pages.
- Use ink panels for code and architecture diagrams; vermilion only as a signal.
- Remove the autoplay technology ticker; replace it with a static capability line.
- Remove category/visibility filters; four curated projects do not need filter chrome.
- Keep motion restrained: masked hero lines, one-time reveals, tactile hovers, no
  scroll-jacking, no custom cursor, reduced-motion respected.

## 5. Technical approach

- Preserve the static HTML + compiled Tailwind + vanilla JS stack.
- Move shared component CSS from the inline `<style>` block into `tailwind.input.css` and
  rebuild `styles.css`, so case pages share the system.
- Add `site.js` for shared header, reveal, copy, toast, year, active-nav, and local-time
  behavior. Keep page-specific API and form logic inline on the home page.
- Add `case-study.js` for table-of-contents scrollspy on case pages.
- Keep the FastAPI backend and the opt-in `window.PORTFOLIO_API_BASE` contract.
- Patch curated home rows from the API by slug instead of replacing the bespoke layout.
- Keep the inquiry form and its full fallback behavior.
- Remove the project modal, filters, and marquee; retire their CSS/JS and update tests/docs.
- Add per-page metadata, canonical URLs, Open Graph, JSON-LD, `sitemap.xml`, and a custom
  `404.html`.
- Keep the backend seed aligned with corrected project facts; remove Razorpay claims.

## 6. Phases and gates

1. **Foundation** — plan doc, shared CSS, shared JS, tokens, header/footer, base components.
   Gate: `html-validate`, static browser check, no regressions in form/API setup.
2. **Home recomposition** — hero, work ledger, engineering, about, contact, footer.
   Gate: responsive 320–1440, keyboard, reduced motion, no-JS, contrast, API fallback.
3. **Case studies** — template + four pages with evidence-based content and figures.
   Gate: content truth review, internal links, headings, print, mobile, TOC.
4. **Résumé** — HTML + PDF generation + nav/contact integration.
   Gate: PDF text extraction, links, one-page check, print.
5. **Data/API alignment** — corrected claims, seed alignment, frontend patch behavior.
   Gate: pytest, API integration, static fallback, console-clean.
6. **Assets & SEO** — sanitized screenshots, diagrams, OG images, sitemap, 404, metadata.
   Gate: image dimensions/CLS, Lighthouse, link checks, structured data.
7. **Full QA** — accessibility, responsive, performance, regression, docs.
   Gate: zero failures; update README, DESIGN, PRD, TRD, AGENT.

## 7. Verification matrix

- `npx html-validate` on every HTML page.
- Playwright: static home, API path, nav, mobile drawer, case-study links, résumé, contact
  form `201`/`422`/`429`/network failure, no-JS, print, reduced motion, TOC.
- Axe or equivalent accessibility scan on home + one case study.
- Responsive screenshots at 320, 360, 375, 390, 768, 1024, 1440.
- Lighthouse mobile: Performance ≥ 95, Accessibility/Best Practices/SEO 100.
- Backend `pytest` with updated seed tests.
- Link checker for internal and external URLs.
- PDF: opens, text is selectable, links work, one page.

## 8. Required inputs (non-blocking for foundation)

1. LinkedIn profile URL — required before the contact section is final.
2. Résumé facts: internship dates, any additional roles, and confirmation of the Cisco
   Python Essentials 1 certification. A supplied PDF is also acceptable.
3. Summra screenshots — preferred; otherwise the case study uses an architecture figure.
4. Permission to use sanitized SVM showcase frames. If not, it uses a role/module figure.
5. Optional: redacted GCET/Hariom screenshots, and a portrait for the About section.

Until supplied, the build uses truthful non-UI figures and omits unverified links. No
placeholder names, fake screenshots, fake dates, or fake metrics will be added.

## 9. Completion record

All seven phases are implemented. Final state:

**Delivered**

- Rebuilt `index.html` as a project-first dossier: editorial hero with project index,
  four-row selected-work ledger, engineering exhibit, about/experience record, grouped
  toolkit, contact with API/email fallback, and footer.
- Added `work/summra-ai.html`, `work/svm-school-management-system.html`,
  `work/gcet-event-management-system.html`, and `work/hariom-machinery-erp.html`. Each has
  10–11 sections, a sticky TOC, evidence labels, and truthful actions.
- Added `resume.html` and `assets/resume/Yug-Sathavara-Resume.pdf` (1 A4 page, selectable
  text).
- Moved shared component CSS into `tailwind.input.css` and rebuilt `styles.css`.
- Added `site.js`, `case-study.js`, `404.html`, `sitemap.xml`, updated `robots.txt`, a
  regenerated `og-image.png`, and self-hosted WOFF2 fonts in `assets/fonts/`.
- Removed the modal, filters, marquee, and their JS/CSS. The static ledger patches by slug
  when the API is configured and remains the default otherwise.
- Corrected seed facts and frontend copy: no Razorpay, no unsupported role-portal metric,
  no GCET Python claim, no `Html.5`, and private projects keep no repo/demo URL.
- Sanitized SVM admin-panel frame committed at `assets/projects/svm-admin-dashboard.webp`.

**Verification**

```text
html-validate         7 pages, 0 errors
axe-core              all 7 pages × desktop/mobile, 0 violations
Chromium integration  11/11 checks against live API + static server
Responsive            320/390/768/1024/1440, 0 horizontal document overflow
Lighthouse (mobile)   home and case page: Performance 98, A11y 100, BP 100, SEO 100
CLS                   0
Backend               pytest 72 collected — 71 passed, 1 optional MySQL test skipped
PDF                   1 page, selectable text, verified content
External links        GitHub profile and both public repos return 200
```

**Known limits and open inputs**

- LinkedIn URL is still unverified and intentionally omitted.
- AppCrown Infotech internship dates are still undocumented; the résumé labels the role
  without dates rather than inventing them.
- The Cisco Python Essentials 1 certification is carried over from the previous site and
  still awaits independent confirmation.
- Summra has no app screenshot (architecture figure used); GCET and Hariom have no public
  UI (workflow/module figures labeled as reconstructed).
- The Vercel URL in README/canonical metadata did not respond during external link checks;
  deployment remains unverified and the canonical target is marked pending.
- The backend remains undeployed; no project demo URLs exist.
