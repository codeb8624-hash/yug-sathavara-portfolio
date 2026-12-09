# Motion & Micro-Interaction Pass — Plan

Status: implementation complete and verified. UI, layout, tokens, type, content, navigation, and backend unchanged.

## 1. Audit of current motion

| Area | Existing behavior | Source |
| --- | --- | --- |
| Global easing | `--ease-out: cubic-bezier(0.16, 1, 0.3, 1)` | `tailwind.input.css` |
| Hero name | Two masked lines slide from `translateY(105%)` over `0.85s`, delays `80/200ms` | `.line-reveal` |
| Scroll reveal | `.reveal-up`: fade + `24px` rise, `0.7s`, observed at `8%` with `rootMargin -6%`, one-shot; delays `100/200/300ms` | `site.js`, CSS |
| Buttons | `-2px` lift, hard shadow deepen, press return | `.btn-primary`, `.btn-secondary`, `.btn-brutal` |
| Links | `.link-arrow` arrow moves `2px` diagonally; `.link-muted` color only; nav color + active text underline | CSS |
| Project rows | Background tint, figure border turns vermilion, `5px 5px` shadow | `.ledger-row:hover` |
| Mobile menu | Instant `hidden` toggle; no enter/exit transition | `site.js`, Tailwind `hidden` |
| Toast | `translateY(6rem)` + fade, `0.3s` | `.toast` |
| TOC | Color and `padding-left` transition; `aria-current` color only | `.toc-link` |
| Reduced motion | Scroll behavior auto, all durations collapsed, `.line-reveal` / `.reveal-up` forced visible | CSS |
| No-JS | Reveals visible, mobile drawer static, composer replaced by email | `noscript` CSS |
| Print | Reveals visible, animation/transition removed, nav chrome hidden | CSS |

## 2. Conflicts and risks

1. Hero lede is the mobile LCP element. Animating its opacity from 0 would delay LCP; use transform-only for that element.
2. The case title is the case-page LCP. Use transform-only entrance for the title; fade smaller metadata after it.
3. `.reveal-up` already covers most sections. Adding a second reveal system would double-hide content. Extend the existing observer instead.
4. The approved design system bans magnetic cursor effects, scroll hijacking, layout-property animation, and long autoplay. The optional magnetic CTA is therefore deliberately omitted.
5. Tailwind's `hidden` is `display:none`; a smooth drawer needs modern discrete `display` transitions with an instant fallback.
6. All new hiding must be gated behind `.js` and `prefers-reduced-motion: no-preference` so no-JS and reduced-motion users always see content.
7. Any image zoom must be clipped by the existing `.plate` overflow so no layout shift occurs.

## 3. Proposed changes

### Hero
- Add `.hero-enter` keyframes (`opacity + translateY(14px)`, `0.68s`) with per-element delay classes.
- Sequence: meta `40ms` → availability `90ms` → name lines (existing) → lede `280ms` (transform only) → three CTAs `360/410/460ms` → tech line `520ms` → project index `320ms`.
- Gate under `.js` and `prefers-reduced-motion: no-preference`.

### Projects
- Actual images (`.figure-frame img`) scale to `1.025` over `0.6s` on hover/focus-within, clipped by `.plate`.
- CTA arrows translate `2px` on hover/focus; existing ledger border/shadow/background transitions stay.
- Keep hover effects to fine pointers.

### Scroll reveal
- Extend `site.js` observer to include `.reveal-figure` (case lead figures).
- Batch intersecting elements and apply `55ms` stagger between related items, capped at `220ms`; keep existing `delay-*` classes authoritative.
- Add `will-change: auto` once revealed.

### Interactive elements
- Nav hover underline grows via `transform: scaleX()` for non-active links; active underline unchanged.
- Prose/contact links transition color and underline color.
- Focus-visible arrow parity for `.link-arrow`, hero index, and next-project.
- No magnetic effect (banned by DESIGN.md).

### Case pages
- Title rises `10px` over `0.55s` (transform only); deck/meta fade at `60/120ms`.
- TOC active indicator: 2px vermilion bar scales from `scaleY(0)` to `1`, no layout impact.
- Smooth anchors already exist via `scroll-behavior: smooth` + scroll margins.
- `.reveal-figure` fades and rises `12px` for case lead figures.

### Micro-interactions
- Copy button: success flash (`scale 1 → 1.04 → 1`, sage color) plus the existing toast.
- Mobile drawer: `220ms` fade/`-8px` slide with `display` discrete transition; instant if unsupported.
- All motion transform/opacity except color/border transitions.

## 4. Guardrails

- No token, spacing, typography, markup structure, content, API, or navigation changes.
- New CSS only; `styles.css` rebuilt after edits.
- No new dependencies.
- Reduced motion: no entrance animation, no stagger, no image zoom, no drawer slide.
- No-JS: all content visible, drawer static.
- Print: animation and transform removed.
- Target total hero entrance under `1.1s`; UI micro-interactions `150–300ms`; reveals `0.6–0.7s`.

## 5. Verification plan

1. Before/after settled screenshots at `1440×950` and `390×844` for home hero, work, engineering, about, contact, case hero, mobile menu.
2. `html-validate` on all seven pages.
3. Axe WCAG A/AA on all pages, desktop and mobile.
4. Chromium integration suite (11/11).
5. Responsive overflow at `320/390/768/1024/1440`.
6. Reduced-motion pass: computed opacity/transform visible, no running animations, screenshots.
7. Keyboard pass: skip link, nav, mobile drawer open/Escape/focus return, TOC, copy button.
8. Console/page errors, CLS, Lighthouse mobile home + case page.
9. Element bounding-box comparison to confirm no layout movement.
