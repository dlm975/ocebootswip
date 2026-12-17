---
name: oceboots-design-system
description: The OCEBOOTS website design system (Shopify Horizon theme in this repo) — brand palette and colour schemes, Inter Display typography and weights, the iridescent foil finish (oce-holo.webp), the 3D foil "key" buy buttons and foil disks, the Super Like gold, sale/price styling, Google Material Symbols icons, Motion animation rules and house timing, component patterns (menus, drill-downs, cards, cart, filters, search, Tinder) and copy rules. Use this skill whenever you design, build, restyle, review or extend anything for oceboots.com or this theme — a new section, snippet, block, popup, email graphic, social graphic, launch video or mock-up — or when someone asks "what colour / font / weight / radius / animation does the site use", even if they don't say "design system". Also use it before changing CSS in assets/base.css, snippets/brand-typography.liquid or snippets/theme-styles-variables.liquid.
---

# OCEBOOTS design system

OCEBOOTS sells new and pre-owned elite football boots (Auckland, New Zealand; ships worldwide).
The site is a heavily customised Shopify **Horizon** theme. The look: clean white pages, near-black
ink, big bold upright **Inter Display** headings in mixed case, product photos on white, and one
signature finish — a drifting **iridescent liquid foil** — used sparingly on the things that matter
(buy buttons, round arrow "coins", progress fills, the Tinder flame). Gold appears only for the
Tinder **Super Like**. Red is reserved for sale. Green means trust and success.

Everything below was read from the code. When this file and the code disagree, the code wins —
check the source file named next to each rule, then fix this skill.

## Where the system lives (source of truth)

| What | File |
|---|---|
| Brand palette + radii (CSS variables) | `snippets/theme-styles-variables.liquid` (`:root`, "Brand palette") |
| Colour schemes, button/badge/cart settings | `config/settings_data.json` (`current`) |
| Typography override (Inter Display, weights, prices) | `snippets/brand-typography.liquid` (on when Theme settings › Typography › "Use Inter display brand font", `settings.brand_font`) |
| Foil buttons, foil disks, foil fill, stars, sale prices, filter styling | `assets/base.css` (from about line 4138 to the end) |
| Icons | `snippets/gicon.liquid` (Google Material Symbols) |
| Animation library | `assets/motion.js` (built from `scripts/motion-entry.js`), mapped in `snippets/scripts.liquid` |
| Project rules | `CLAUDE.md` |

Read `references/tokens.md` for every value (colours, schemes, type scale, radii, shadows, blurs).
Read `references/components.md` for how each existing component looks and behaves before building
something similar — reuse the pattern rather than inventing a new one.
Read `references/motion.md` before writing any animation.

## The rules that matter most

### 1. Colour
- **Ink `#121212`** is the primary text, button and "selected" colour. Body text is **navy `#1F2937`**.
  Muted text is `rgb(18 18 18 / 0.55)` or slate/muted (`#334155`, `#64748B`). Light panels use
  **mist `#F1F5F9`** (cart drawer, notices). Page background is white.
- **Blue `#3897F0`** (the Instagram verified-tick blue) is the brand accent and attention colour.
  Note: `--brand-red` is deliberately aliased to this blue, and `--brand-green-strong` to ink —
  legacy names kept so old sections still work. Don't read the variable names literally.
- **Green `#25D366`** (WhatsApp tick green) = trust and success: star ratings, free-shipping
  progress, "unlocked", ticks, quick add (scheme 6), secondary buttons in scheme 1.
- **Sale red `#E8323C`** is the only red: the "Sale" menu item, "% off" text on cards and the
  product page, "Sale:" price label. It is a literal hex in CSS, not a variable.
- **Gold** is only for the Tinder Super Like (gradient in `references/tokens.md`). Don't use gold
  for anything else; it would dilute what the Super Like means.
- **Iridescent foil** is a texture, not a colour: `assets/oce-holo.webp` over lilac `#C9C6F5`.
  Never imitate it with a CSS rainbow gradient — use the texture.

### 2. Typography
- One family everywhere: **Inter** (Google Fonts variable font, `opsz 14..32`, weights 100–900),
  set as `--font-oce`. Headings use the **display optical size** (`font-variation-settings: 'opsz' 32`).
- **Upright and mixed case only.** `brand-typography.liquid` forces `font-style: normal` and
  `text-transform: none` on every element (except the classic BFSALE badge), and sets
  `font-synthesis: none`. So "uppercase" options in the theme editor have no effect — if you need
  capitals, type them (e.g. the Tinder intro "FIND YOUR PERFECT BOOT").
- Headings: hero/page **h1 750**, `-0.04em`, line-height `0.95`; product title **750**, `-0.03em`,
  1.02, 27px; h2/h3 **700** `-0.02em`; h4/h5 **650** `-0.01em`; h6 **560**. Buttons **560**.
  Body **400**, 15px, line-height 1.55. Size buttons/variant pills **480**, tabular figures.
- **Prices are never bold**: weight 400, `-0.01em`, tabular figures (`tnum`). Card prices 12px,
  product page price 22px. "Was" prices are muted (50% foreground) and struck.
- Product card titles: 13px (0.8125rem), **700**, `-0.01em`, line-height 1.3.
- Big "menu-style" type (Shop by Silo / Shop by Size / filters): names at 1.75rem/700/`-0.035em`,
  US/UK/EU at 2.25rem/700/`-0.04em` with the unselected ones at 22% opacity.
- Oswald (700 italic) survives in exactly one place: the *classic* BFSALE badge
  (`snippets/bfsale-badge.liquid`), which is off by default (`sale_badge_style: flat`).

### 3. Shape, depth, surfaces
- Radii: `--brand-radius-sm` 10px, `--brand-radius-md` 14px (= the theme's button radius setting),
  `--brand-radius-lg` 20px; **999px pills** for selectors, tags, switches and chosen sizes.
  Dropdown trays 22px. Product page Add to cart 12px (to match Shop Pay beside it).
- Dropdowns/trays: white, `0 0 0 1px rgb(18 18 18 / 0.04)` hairline plus a soft drop
  `0 22px 34px -18px rgb(18 18 18 / 0.22)`.
- Overlays blur what's behind rather than just darkening it. Dark game/modal scrims are near-black
  at ~0.68 with ~12px blur; the search sheet is a nearly opaque white sheet. Animated blur is
  expensive: apply `backdrop-filter` only once the overlay has settled (see `references/motion.md`).

### 4. The signature finishes (reuse the classes; don't rebuild them)
- **Text and coin** (`.oce-tc`, the product page's Add to cart and the mini product page's
  Checkout now): no box; big words, the size and price stacked beside them, a foil coin straight
  after; the whole row is the button. See `references/components.md`.
- **Shoebox label** (`blocks/shoebox-label.liquid`): the product page's size, condition, real-label
  photo and DHL arrival stamp on one ink card, sizes as a type line with a US / UK / EU switch.
- **Foil key buttons** (the other buy / add-to-cart / checkout buttons: floating buy bar, cart, add-ons): dark face
  `linear-gradient(180deg, #34343C, #17171C 55%, #0E0E12)` with white text, edged in drifting foil,
  thicker bottom/left edge so it reads as a 3D key; hover lifts 1px/-1.5px with a single glint;
  press drops the face onto its edge. Disabled = flat 10% ink, no foil. Selectors in
  `assets/base.css` — add a new buy button to that `:is(...)` list instead of restyling it.
- **Foil disk / coin** `.oce-disk` (also `.popcat__arrow`): round lens of foil with highlights; used
  for round arrows, the Tinder launcher and its "love" button.
- **Foil fill** `.oce-foil-fill`: a strip of foil for progress bars.
- **Stars** `.oce-stars`: five Material stars masked in green (`--oce-star` sets the height).
- All foil animations stop under `prefers-reduced-motion`.

### 5. Icons
Every icon is a **Google Material Symbol, outlined, weight 400** (`-fill` names for solid ones),
rendered with `{% render 'gicon', name: 'close', size: 16, class: '…' %}` in `currentColor`.
To add one, paste the path from Google's SVG download into `snippets/gicon.liquid`'s `case` list.
`assets/icon-*.svg` and `snippets/icon.liquid` are Material too. Brand logos (payment marks,
Shopify, Instagram, social) stay as the brands' own artwork. Available names are listed in
`references/tokens.md`.

### 6. Motion
Build animations with **Motion** (`import { animate, spring, stagger } from 'motion'` in module
scripts; `import('motion')` in classic scripts). **House timing: 0.55s
`cubic-bezier(0.3, 0.7, 0.3, 1)`** for things moving into place; **quick fades ~0.18–0.25s** on the
way out. The bar to meet is the menu drawer: smooth, no one-frame flashes or jumps, interruptible,
measured and started in the same frame, heights eased, `prefers-reduced-motion` respected.
Simple state changes (colour, opacity on hover) can stay CSS transitions. Details and the patterns
that have worked (and failed) are in `references/motion.md`.

### 7. Copy and content
- Plain, short, friendly British/NZ English; sentence case for UI copy. Brand is **OCEBOOTS**
  (all caps). Product titles keep the brand's own capitalisation — but **"adidas" is always shown as
  "Adidas"** (templates apply `| replace: 'adidas', 'Adidas'`).
- **Never show a street address or phone number** anywhere on the site ("Auckland" is as far as
  location goes).
- Prices show the **currency code** on product pages, cards and the cart
  (`money_with_currency`), e.g. "$269.90 NZD". Card "was" prices round up to whole units
  (`snippets/was-price.liquid`).
- Marketing sign-ups keep the consent line ("By signing up you agree to hear from OCEBOOTS.
  Unsubscribe any time.").
- Sale wording: "% off" in lowercase ("30% off"), the card price as "Sale: $269.90 NZD", the
  product page as a small muted "was …" over the price with the red "% off" beside them. Percentages
  round **up to the nearest 5**.

## Working method for a new piece of UI

1. Find the nearest existing component in `references/components.md` and open its file. Copy its
   structure and tokens; that's what keeps the site consistent.
2. Use the brand variables (`--brand-ink`, `--brand-mist`, `--brand-blue`, `--brand-radius-*`,
   `--font-oce`) and the colour-scheme variables rather than new hexes. The few literal hexes
   that are part of the system (sale red `#E8323C`, foil base `#C9C6F5`, gold stops) are listed in
   `references/tokens.md`.
3. Headings: Inter 700–800 with `opsz 32` and negative tracking; prices 400 tabular.
4. Icons through `gicon`; animation through Motion with house timing; reduced motion handled.
5. Check phones first (iPhone 13, 390×664) and desktop, on the swatch-test preview theme
   (see `CLAUDE.md` for the branch, preview URL and theme-sync rules — never touch the live theme).

## For off-site work (social posts, launch videos, emails, mock-ups)
- Fonts: Inter Display (opsz 32) at 750 for headlines (ExtraBold 800 is the punchier option);
  body Inter 400–600.
- Dark brand backdrop used in the launch film and Tinder: near-black `#07070A`–`#121212` with a
  very soft, heavily blurred foil glow; white type; foil texture for "special" words; gold only for
  Super Like / reward moments; green for "love/like", red `#FF4D5E`-ish only for "pass" in the game.
- Product imagery: boots on pure white, contained (not cropped), rounded white cards.
