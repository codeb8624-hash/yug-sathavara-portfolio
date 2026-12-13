# Design System: Yug Sathavara — Editorial Systems Portfolio

> Single source of truth for the portfolio's visual language. The implementation lives in `index.html`, `styles.css`, and `tailwind.config.js`. Any token change must be mirrored in all three and recorded here.

## 1. Visual Theme & Atmosphere

A neo-brutalist editorial ledger for an engineer: warm paper, exposed structural rules, tight display type, and hard offset shadows. The page should feel like a well-kept technical dossier rather than a SaaS landing page — precise, candid, and confident, with visible evidence of the systems behind the résumé.

- **Density: 4 / 10 — Daily App Balanced.** Generous section spacing and readable line lengths, with information-rich project rows and a technical spec panel.
- **Variance: 8 / 10 — Offset Asymmetric.** A 12-column editorial grid, an 8/4 hero, an asymmetric 5/4/3 metric row, and a full-width numbered project ledger. No centered hero and no three-equal-card feature row.
- **Motion: 5 / 10 — Fluid CSS, Restrained.** One-time entrance reveals, masked title lines, and tactile hover shifts. Motion supports hierarchy; it never delays reading.
- **Texture:** A faint 64px architectural grid on the paper background. Borders, rules, and offset shadows carry the structure — not glassmorphism, gradients, or glows.
- **Voice:** First-person, specific, and honest. Public repositories are labeled public; private builds are labeled private case studies and route to contact instead of a dead link.

The result should read as “engineer’s field notebook, art-directed” — warm enough for editorial, strict enough for a systems portfolio.

## 2. Color Palette & Roles

| Token | Hex | Role | Usage |
| --- | --- | --- | --- |
| **Canvas Paper** | `#F6F5F0` | Primary background | Page canvas, card fills, form fields, light surfaces |
| **Warm Surface** | `#EFECE4` | Secondary surface | Spec panels, metric tiles, project section band, pills |
| **Charcoal Ink** | `#121212` | Primary text and structural anchor | Headlines, body copy, borders, footer, dark buttons |
| **Muted Ash** | `#575652` | Secondary text | Metadata, captions, labels, descriptions |
| **Hairline** | `#DCDAD2` | Low-contrast separators | Internal card rules, table dividers, input edges |
| **Signal Vermilion** | `#E63900` | Decorative accent | Large periods, rules, marker bullets, card hover shadow |
| **Deep Vermilion** | `#C23000` | Accessible action accent | Small labels, section indices, primary buttons, link hovers, focus rings |
| **Amber** | `#FFB27A` | Dark-surface signal | Hover and focus states inside the charcoal footer |
| **Sage** | `#1B6B4A` | Status signal | Availability dot, “completed” credential state |

**Contrast guardrails (verified):**

| Pair | Ratio | Verdict |
| --- | --- | --- |
| Ink `#121212` on Paper `#F6F5F0` | 17.16:1 | AAA |
| Ash `#575652` on Paper | 6.73:1 | AA / AAA for normal text |
| Ash on Surface `#EFECE4` | 6.22:1 | AA |
| Deep Vermilion `#C23000` on Paper | 5.18:1 | AA for normal text and controls |
| Deep Vermilion on Surface | 4.79:1 | AA |
| Paper on Deep Vermilion | 5.18:1 | AA |
| Amber `#FFB27A` on Ink | 10.62:1 | AAA |
| Sage `#1B6B4A` on Surface | 5.48:1 | AA |

**Color rules:**

1. `#E63900` is a display accent only. At 3.89:1 on Paper and 4.42:1 on Ink it is **not** approved for small text, body copy, or button fills.
2. Use `#C23000` for every small text accent, primary button fill, active nav state, and focus ring on light surfaces.
3. Never use pure black (`#000000`). The darkest value is Charcoal Ink `#121212`.
4. Never introduce purple, blue-neon, or multicolor gradient accents. The palette is one warm neutral family plus signal vermilion.
5. On charcoal surfaces, switch interactive hover/focus color to Amber `#FFB27A`; never use Deep Vermilion there.
6. Status color is semantic only: Sage means available or completed. It is not a decorative third accent.

## 3. Typography Rules

| Role | Family | Character | Usage |
| --- | --- | --- | --- |
| **Display** | `Space Grotesk` | Geometric, tight, confident | `h1`–`h3`, metric numbers, case titles |
| **Body** | `Plus Jakarta Sans` | Warm, readable, neutral | Paragraphs, project summaries, form copy |
| **Technical** | `JetBrains Mono` | Precise, mechanical | Section indices, metadata, tags, buttons, timestamps, URLs |

**Scale in use:**

- Hero `h1`: `48px` mobile → `72px` tablet → `84px` desktop, line-height `0.96`, uppercase, letter-spacing tight.
- Section `h2`: `30px` mobile → `36–48px` desktop, line-height tight.
- Project `h3`: `24px` mobile → `30px` desktop.
- Body: `16px` mobile → `18px` desktop, line-height `1.65–1.75`.
- Technical labels: `10–14px`, uppercase, letter-spacing `0.05–0.16em`.
- Metric numerals: display face at `30–36px`; numerals are not forced into monospace because density remains below 7.

**Typography rules:**

1. Hierarchy comes from weight, case, color, and spacing — not from screaming every heading.
2. Keep body measure near 60–70 characters. Hero supporting copy uses `max-w-2xl`; narrative sections use an 8-column measure.
3. Uppercase is reserved for display headlines, technical labels, buttons, and status chips. Paragraphs stay sentence case.
4. `Inter` is banned. Generic serifs (`Times New Roman`, `Georgia`, `Garamond`, `Palatino`) are banned. If an editorial serif is ever introduced, it must be a distinctive modern cut such as `Fraunces`, `Instrument Serif`, or `Editorial New` — never a system default.
5. Fonts are self-hosted WOFF2 files from `assets/fonts/`, preloaded with `font-display: swap`; the system sans fallback must remain readable if a font fails.
6. Never use gradient text on headlines. The vermilion period is the only decorative typographic color.

## 4. Component Stylings

### Buttons

- **Primary:** Deep Vermilion `#C23000` fill, Paper text, `1px` Ink border, `3px 3px 0` Ink offset shadow, `6px 14px`-style padding, `6px` radius, mono uppercase label.
- **Secondary:** Paper fill, Ink text, same border and hard shadow; hover shifts to Warm Surface.
- **Dark action:** Ink fill, Paper text; hover becomes Deep Vermilion with Paper text.
- **Tactile states:** Hover translates `-2px, -2px` and deepens the shadow to `5px 5px 0`; active translates `1px, 1px` and collapses the shadow to `1px 1px 0`.
- No outer glows, no blurred drop shadows, no pill-shaped primary buttons. Minimum target `44px` high.

### Cards and panels

- **Editorial card:** Paper fill, `1px` Ink border, `4px 4px 0` Ink shadow, `12px` radius. Hover translates `-3px, -3px` and turns the shadow Signal Vermilion `7px 7px 0`.
- **Flat information panel:** Paper or Surface fill, `1px` Ink border, `12px` radius, no shadow. Used for timeline entries, form container, and education tiles.
- **Project ledger:** Full-width numbered rows separated by rules at every breakpoint; copy and figure split 6/6 at `lg`. No 3-equal-card row.
- **Metric bento:** 12-column row split `5 / 4 / 3` at `lg`; stacks to two columns at `sm` and one column on mobile.
- **Skill matrix:** Four columns only at `lg`; two at `sm`; one on mobile. These are reference tables, not marketing feature cards.

### Navigation

- Sticky paper header, `64px` tall plus `1px` Ink border, `backdrop-blur-md`, `bg-paper/90`.
- Brand monogram is a `36px` Ink square with Paper mono initials.
- Desktop links are mono, uppercase, `44px` targets, Deep Vermilion on hover.
- Mobile menu button is a `44×44px` bordered square; the open drawer is an absolute overlay below the header so the header never grows. The drawer closes on link activation, outside click, `Escape`, and breakpoint change; focus returns to the button on `Escape`.
- `aria-expanded`, `aria-controls`, and an accurate open/close label are mandatory.

### Inputs and forms

- Label above the field, mono uppercase, Ash. Helper copy above the group; no floating labels.
- Field: Paper fill, `1px` Ink border, `6px` radius, `14px` text. Focus uses a `2px` Deep Vermilion ring with a `2px` surface offset.
- Every control carries a visible label, `name`, and the correct `autocomplete` token.
- When an API base is configured, the composer submits JSON to `/api/v1/inquiries` and only claims success after a `201` response. The submit button shows a busy label, sets `aria-busy`, and stays disabled while the request is pending or a `429` cooldown is active.
- With no API base, the composer makes no request. Its helper copy says it prepares a prefilled email draft, the button reads “Compose Email Brief →”, and submission reveals the `mailto:` link.
- `422` messages map to the affected fields with `aria-invalid`; `429`, timeout, and network failures use the inline status region and offer a prefilled `mailto:` draft. Never use `alert()` for form feedback.
- When JavaScript is unavailable, hide the composer and show a direct email link instead.

### Project ledger

- Full-width numbered rows separated by `1px` Ink rules; no card grid and no filters.
- Each row pairs editorial copy with a figure: a reconstructed architecture diagram, a labeled module map, or a sanitized real UI frame.
- Desktop is a 6/6 split inside a 12-column grid; alternating rows place the figure first. Below `lg`, copy and figure stack.
- Public projects show a GitHub link only when the repository exists. Private projects show “Request walkthrough” and route to `#contact`; they never receive a repo or demo URL.
- API data patches `data-field` hooks by slug. The static row remains visible if the request fails.

### Case files

- Dedicated pages at `work/<slug>.html` with a 10–11 section dossier and a sticky table of contents at `lg`.
- Sections use numbered mono indexes, large display headings, and a narrow prose measure.
- Figures carry a label bar, `Fig.` number, and a caption stating the evidence source and limitation.
- Every case page ends with a next-case link and a walkthrough/contact path.
- Architecture and data-model content for private work is explicitly labeled as reconstructed from documented scope, never as audited source.

### Toast and status

- Toast: Ink panel, Paper text, `4px 4px 0` Signal Vermilion shadow, `role="status"`, `aria-live="polite"`.
- The toast is non-interactive (`pointer-events: none`) so it never blocks a control.
- Copy actions report success only after the clipboard write resolves. Failure returns a manual-copy message with the text.

### Focus and targets

- Global `:focus-visible`: `3px` Deep Vermilion outline at `3px` offset.
- On Ink surfaces: `3px` Amber outline.
- All interactive controls are at least `44px` high; compact text links receive padding or inline-flex alignment rather than a larger visual box.
- The skip link is fixed at `top: 12px`, translated off-screen until focused, then appears instantly with a visible 44px target.

## 5. Layout Principles

- **Canvas:** `max-width: 80rem` (`max-w-7xl`), centered, with `16px` mobile / `24px` tablet / `32px` desktop gutters.
- **Grid:** CSS Grid with a 12-column desktop system. Flexbox is used only for inline groups and rows, never percentage math.
- **Hero:** Asymmetric 8/4 split at `lg`; headline and action copy on the left, a numbered selected-work index on the right. Single column below `lg`.
- **Sections:** Alternating Paper and Surface bands, separated by `1px` Ink rules. Section rhythm is `64px` mobile and `96px` desktop.
- **About:** 4-column heading / 8-column narrative at `lg`; metric bento `5 / 4 / 3`.
- **Work:** Section intro at 4/8, then a full-width ledger of four project rows; each row is a 6/6 copy/figure split at `lg`.
- **Experience:** 4-column heading / 8-column timeline at `lg`; education and certification split 2-up at `sm`.
- **Contact:** 6/6 split at `lg`; direct contact chips on the left, framed composer on the right.
- **Anchor navigation:** Sections use `scroll-margin-top: 5rem` so in-page links clear the 65px sticky header. `#contact` is a programmatic focus target (`tabindex="-1"`, labelled by its heading), so walkthrough CTAs land with focus in the contact section.
- **Footer:** Ink band with Paper mono text, three 44px social/action targets.
- **Responsive contract:** Verified zero horizontal overflow at `320`, `360`, `375`, `390`, `768`, `1024`, and `1440px`. All multi-column layouts collapse to one column below `768px`, except intentional two-up chips and education tiles.
- **Print:** All reveal states are forced visible, transitions and animations stop, the header becomes static, the case sidebar is hidden, and interactive-only chrome (toast, skip link, mobile menu) is hidden.
- **No-JS:** Content is visible by default because hidden reveal states are gated behind `.js`. The compiled stylesheet carries the full layout; the mobile nav links display statically, and the contact composer is replaced by a direct email link.

## 6. Motion & Interaction

- **Easing:** `cubic-bezier(0.16, 1, 0.3, 1)` for entrances and hover shifts. No linear easing.
- **Entrance reveal:** `.reveal-up` moves `28px` up and fades from `0` to `1` over `0.75s`; stagger delays are `100 / 200 / 300 / 400ms`.
- **Hero line reveal:** masked lines slide from `translateY(105%)` to `0` over `0.85s`, with `80 / 200 / 320ms` delays. The mask prevents ascender/descender clipping.
- **Hover:** cards and buttons translate by `-2px` or `-3px`; the offset shadow deepens. No scale-up, no glow, no rotation.
- **Performance:** animate only `transform` and `opacity` for movement. Color transitions are allowed for hover/focus feedback. Never animate `top`, `left`, `width`, or `height` for motion. The background grid is a static CSS image, not a filter or animated canvas.
- **Reduced motion:** `prefers-reduced-motion: reduce` sets scroll behavior to auto, disables the pulsing dot and repeated motion, collapses all transition/animation durations, and forces reveals visible.
- **Keyboard parity:** every mouse interaction has a keyboard path. The mobile drawer closes on `Escape` and returns focus to its button; the code block is focusable so it can be scrolled with the keyboard.
- **No custom cursor.** Native cursor affordances only.

## 7. Anti-Patterns (Banned)

### Visual

- No emojis anywhere.
- No pure black `#000000`; use `#121212`.
- No neon or outer-glow shadows. Offset shadows are hard, opaque, and structural.
- No decorative gradient meshes, aurora backgrounds, or gradient text. The architectural grid is the only background treatment.
- No glassmorphism, frosted panels, or translucent cards beyond the header’s functional `backdrop-blur`.
- No centered hero at desktop; keep the asymmetric 8/4 composition.
- No 3-equal-card feature rows. Use the numbered ledger, asymmetric bento, or divider-based lists.
- No overlapping text and images; every element gets its own spatial zone.
- No custom mouse cursors, cursor trails, or magnetic cursor effects.
- No oversized rounded pills for primary actions; `6px` radius is the default for buttons and fields.
- No more than one decorative accent family. Vermilion is the signal; Sage and Amber are functional states only.

### Typographic

- No `Inter`.
- No generic serif fonts (`Times New Roman`, `Georgia`, `Garamond`, `Palatino`).
- No all-caps body paragraphs.
- No gradient-filled headlines.
- No fake stats such as `99.99%` or invented round-number outcomes.

### Motion and interaction

- No scroll-jacking or horizontal scroll hijacking.
- No autoplaying motion longer than five seconds without a pause control.
- No animation of layout properties (`top`, `left`, `width`, `height`) for visual movement.
- No hover-only affordances that hide essential information.
- No `alert()` for feedback; use the status toast.
- No oversized modal that hides essential case-study content from direct links or search.

### Content integrity

- Never present a private or deleted repository as a live public link.
- Never claim “production,” “verified,” file-count, table-count, or deployment facts that cannot be evidenced.
- Private work uses the “Private Case Study” badge and “Request Walkthrough” CTA to `#contact`.
- Public work links only to the verified repositories.
- API-loaded project rows use the same ledger, badge, stack, and CTA rules as the fallback rows. The fallback copy must stay aligned with the backend seed, and API failures must never blank the ledger or invent links.
- An unconfigured static deployment must not call `/api/v1` or surface API errors. It uses the built-in cards and the email composer without console noise; same-origin API hosting is enabled explicitly.
- No placeholder names, fake companies, dead Unsplash links, or filler copy such as “Scroll to explore.”
- No AI copywriting clichés: “Elevate,” “Seamless,” “Unleash,” “Next-Gen,” “Revolutionize.”


### Three-dimensional hero field

- The home hero may include a decorative Three.js wireframe/orbit field, positioned behind all readable content.
- Use only the existing paper, ink, ash, and deep-vermilion palette. No glow, gradient, or glass treatment.
- The scene is non-interactive decoration: it never captures pointer input or changes page content.
- Keep the render budget low (capped pixel ratio and frame rate), pause when the tab is hidden, and render a static frame for reduced-motion users.
- If WebGL or the module CDN is unavailable, the hero content and navigation remain fully usable with no error UI.
- Hide the canvas in print and reduce its opacity on narrow screens.
