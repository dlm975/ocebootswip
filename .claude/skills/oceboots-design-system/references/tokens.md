# OCEBOOTS design tokens

Every value here is copied from the theme. Source file in brackets.

## Contents
1. Brand palette (CSS variables)
2. Colour schemes
3. Semantic colours used as literals
4. Iridescent foil
5. Super Like gold
6. Typography
7. Radii, borders, shadows, blur
8. Buttons
9. Sale and price display
10. Cart drawer settings
11. Icons available in `gicon`
12. Brand assets

---

## 1. Brand palette  [`snippets/theme-styles-variables.liquid`]

```css
--brand-ink:   #121212;  /* primary text, buttons, selected states */
--brand-navy:  #1F2937;  /* body text, button hover */
--brand-slate: #334155;
--brand-muted: #64748B;
--brand-mist:  #F1F5F9;  /* light panels: cart, notices, recs */
--brand-blue:  #3897F0;  /* accent & attention (Instagram verified-tick blue) */
--brand-tick-green: #25D366; /* trust & success (WhatsApp green) */

/* legacy aliases, kept so older custom sections work — names are NOT literal */
--brand-green:        var(--brand-tick-green);
--brand-green-strong: var(--brand-ink);
--brand-red:          var(--brand-blue);

--brand-radius-sm: 10px;
--brand-radius-md: {{ settings.button_border_radius_primary | default: 14 }}px; /* 14px */
--brand-radius-lg: 20px;
```

Page widths: narrow 90rem, normal 120rem, wide 150rem (the store uses `page_width: narrow`).
Content widths: narrow 36rem, normal 42rem, wide 46rem.

## 2. Colour schemes  [`config/settings_data.json` → `color_schemes`]

| Scheme | Background | Heading / text | Primary button | Secondary button | Used for |
|---|---|---|---|---|---|
| scheme-1 | `#FFFFFF` | `#121212` / `#1F2937` | `#121212` bg, white text, hover `#1F2937` | **`#25D366` bg**, `#121212` text | default pages; sale badge scheme |
| scheme-2 | `#F1F5F9` | `#121212` / `#1F2937` | `#121212` | transparent, `#121212` border | mist panels |
| scheme-3 | `#334155` | `#F1F5F9` / `#F1F5F9` | `#121212` | transparent | dark slate; sold-out badge scheme |
| scheme-4 | `#F1F5F9` | `#121212` / `#1F2937` | `#121212` (border `#334155`) | transparent | mist alt |
| scheme-5 | `#121212` | `#FFFFFF` / `#FFFFFF` | **white** bg, `#121212` text | transparent, `#FFFFFFB0` border | dark; **drawers** (`drawer_color_scheme`) |
| scheme-6 | `#25D366` | `#121212` | `#121212` | transparent | **quick add** (`quick_add_color_scheme`) |
| (custom) transparent | `rgba(0,0,0,0)` | `#121212` | `#121212` | transparent | over imagery |
| (custom) blue | `#3897F0` | `#121212` | `#121212` | `#25D366` | blue banners |

Shared in every scheme: border `#64748B` at 15–25% alpha; selected variant = `#121212` bg, white
text (hover `#1F2937`); variant buttons white with `#64748B33` border, hover `#F1F5F9`.

## 3. Semantic colours used as literals

| Colour | Hex | Where |
|---|---|---|
| Sale red | `#E8323C` | "Sale" menu item, card "% off", "Sale:" label, product-page "% off" |
| Muted "was" text | `rgb(18 18 18 / 0.55)` (pdp) · `rgb(var(--color-foreground-rgb) / 0.5)` | struck prices |
| Stars | `#25D366` (`--oce-star-color` to override) | `.oce-stars` |
| Foil base | `#C9C6F5` | under every foil texture |
| Foil shadows | `rgb(90 70 190 / 0.28)`, `rgb(40 30 100 / 0.35)`, `rgb(60 40 140 / 0.22–0.26)` | key buttons, disks |
| Gold (Super Like) | see §5 | Boot Match only |
| Classic BFSALE badge purple | `#5A31F4` | classic badge only (off by default) |

## 4. Iridescent foil  [`assets/base.css`, "Holographic finishes"]

Texture `assets/oce-holo.webp` (seamless both ways), always over `#C9C6F5`, always drifting slowly,
always still under `prefers-reduced-motion`.

| Use | Tile size | Drift |
|---|---|---|
| Key button rim | 420×210 | `oce-rim` 14s linear, to x 420px |
| Disk / coin face | 300×150 | `oce-foil-disk` 16s linear, to x 300px |
| Disk back layer (`::before`, overlay blend, 0.75) | 480×240 | `oce-foil-back` 24s, to (-480px, 240px) |
| Foil fill strip `.oce-foil-fill` | 240×120 | `oce-foil-strip` 14s, to x 240px |
| Foil text (launch film / Boot Match words) | ~360–520 wide | slow sideways drift |

Disk recipe (`.oce-disk`): radial highlight `ellipse 70% 46% at 50% 18%` white 0.85; reflected
highlight `ellipse 60% 36% at 50% 86%` white 0.4; rim darkening `circle at 50% 50%` from 55% to
`rgb(60 40 140 / 0.26)`; inset rim `0 0 0 1px rgb(255 255 255 / 0.55)`; text `#121212`.

## 5. Super Like gold  [`sections/boot-match.liquid`]

- Gold mark / shine (`.bm-goldmark__shape`, 115deg, 260% wide, 2.6s sweep):
  `#9A6400 0%, #E0A514 16%, #FFE07A 28%, #FFFBE6 34%, #FFD24A 42%, #C98A05 56%, #FFE58F 72%, #FFF6CC 78%, #D79C0E 88%, #9A6400 100%`
  with `drop-shadow(0 0 3px rgb(255 196 60 / 0.75))`.
- Gold text on dark (`.bm-gold`, 110deg, 250% wide, 3.2s): `#8A5A00, #C8920F 18%, #F6D365 32%, #FFF6D5 40%, #E2A92A 52%, #B07A06 66%, #F3CF63 82%, #8A5A00`.
- Gold text on white (`.bm-gold--on-light`): deeper stops `#7A4E00, #B07A06, #D9A21B, #8F5F00, #C48B0C, #E0AA2A, #7A4E00`.
- Gold button: `linear-gradient(115deg, #D79C0E, #FFE07A 45%, #E0A514)`, text `#3A2600`, weight 800.
- Gold strip / outline: background `#FFF8E3`, inset `0 0 0 1.5px #E0A514`, text `#5A3C00`/`#A86F00`.
- Glow around a Super-Liked card: `0 0 0 2px #E0A514, 0 0 22px rgb(255 190 50 / 0.65)`.

## 6. Typography  [`snippets/brand-typography.liquid`]

Font: Google Fonts Inter variable, `opsz,wght@14..32,100..900` → `--font-oce: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif`.
Body uses `font-optical-sizing: auto`; display text sets `font-variation-settings: 'opsz' 32`.
Global: every element is `font-style: normal` and `text-transform: none` (except `.bfsale-badge:not(.sale-badge)`); `font-synthesis: none`.

| Role | Size | Weight | Tracking | Line height | Notes |
|---|---|---|---|---|---|
| h1 / hero / page heading | 56px (theme setting) | **750** | -0.04em | 0.95 | opsz 32 |
| Product title (PDP) | 27px | **750** | -0.03em | 1.02 | opsz 32 |
| h2 | 16px setting | 700 | -0.02em | | |
| h3 | 32px setting | 700 | -0.02em | | |
| h4 / h5 | 24px | 650 | -0.01em | | |
| h6 | 12px | 560 | 0 | | |
| Body / paragraph | 15px (0.9375rem) | 400 | | 1.55 | |
| Buttons | | **560** | 0 | | |
| Size buttons, variant pills | | **480** | 0 | | tabular nums |
| Product card title | 13px (0.8125rem) | **700** | -0.01em | 1.3 | |
| Card price | 12px | 400 | -0.01em | | tabular |
| PDP price | 22px | 400 | -0.01em | | tabular |
| Prices anywhere | — | **400 (forced)** | -0.01em | | `tnum` |
| Menu "big type" names (filters, drill menus) | 1.75rem (drawer 1.5rem) | 700 | -0.035em | 1.15 | opsz 32 |
| US / UK / EU switch | 2.25rem | 700 | -0.04em | 1 | unselected opacity 0.22, hover 0.6 |
| Size numbers (filters) | 1.375rem | 700 | -0.02em | | chosen = ink pill |
| "Sale" menu item | 1.5em | **850** | -0.01em | 1 | `#E8323C`, lowercase + capital first letter |
| PDP "% off" | 38px | **850** | -0.035em | 0.75 | `#E8323C` |
| Card "% off" | 0.9375rem | **850** | -0.01em | | `#E8323C`, lowercase, white glow `0 0 6px` |
| Flat sale badge | | 750 | 0 | | blue `#3897F0` pill, white text |

Heaviest weight in regular UI: 850 (sale). Boot Match headlines use 800–900.

## 7. Radii, borders, shadows, blur

- Radii: 10 / 14 / 20 (`--brand-radius-*`), pills 999px, dropdown trays 22px, product-page Add to
  cart 12px, cards `card_corner_radius` 4px, product images 0, badges 100 (pill), popovers 14,
  inputs 4, variant buttons 14, swatches 32.
- Dropdown tray shadow: `0 0 0 1px rgb(18 18 18 / 0.04), 0 22px 34px -18px rgb(18 18 18 / 0.22)`.
- Focus: `outline: 2px solid #121212; outline-offset: 3px`.
- Chosen text option: underline 3px, offset 5px (hover 2px).
- Blur:
  - Full-screen search sheet: `rgb(255 255 255 / 0.94)` + `blur(18px) saturate(140%)`.
  - Mobile dock search: white 0.5–0.8 + `blur(20px) saturate(180%)`.
  - Boot Match scrims: `rgb(6 6 6 / 0.68)`, `blur(12px)` added only after the window has settled
    (`.is-settled`), blur transition 0.3–0.5s linear.

## 8. Buttons

- Theme primary: ink `#121212`, white text, radius 14, border 0, hover `#1F2937`.
- Theme secondary (scheme 1): green `#25D366` with ink text, radius 14, 1px border.
- **Buy / add-to-cart / checkout = foil key** (`assets/base.css`): variables `--key-rim` 2px,
  `--key-edge` 4px, `--key-side` 3px, `--key-press` 3px (smaller variants for `.wl-card__buy`,
  `.pa__add`, `.cart-recs__add`). Face gradient `#34343C → #17171C (55%) → #0E0E12`. Glint every
  4.5s (`oce-face-glint`), once on hover (1.8s). Transition `transform 0.2s cubic-bezier(0.3, 0.7, 0.3, 1)`.
  Applies to: `.product-form-buttons .add-to-cart-button`, `.psb .psb__atc`, `.wlq__add`,
  `.wl-card__buy`, `.pa__add`, `.cart-recs__add`, `.cart__checkout-button`.
- Shop Pay's own button can't be restyled; the Add to cart beside it is rounded 12px to match.

## 9. Sale and price display  [`snippets/price.liquid`, `assets/base.css`]

- Card on sale: red bold lowercase "30% off" on the image's bottom-left (no pill, no flames;
  `.bfsale-fire--card` overrides in `assets/base.css`), and the price line "Sale: $269.90 NZD" (label `#E8323C` 750, no compare-at).
- Product page on sale (`.pdp-sale` grid): small muted "was $380.00 NZD" (14px, 500) over the price,
  the red "% off" (38px, 850) to the right, centred on both lines.
- Percent off = `(compare − price) / compare × 100`, rounded, then **rounded up to the next 5**.
- Card "was" prices: whole units, no decimals (`snippets/was-price.liquid`).
- Currency code shown on product pages, cards and cart items.
- Sale badge style setting: `flat` (default, blue Inter pill "35% off") or `classic` (Oswald italic
  purple badge with animated flames).

## 10. Cart drawer settings  [`config/settings_data.json`]

Background `#F1F5F9`, text `#121212`; title 12px/700, details 10px, price 13px, heading 21px;
image box white, radius 10, padding 6. Checkout label "CHECKOUT w/ FREE Shipping", radius 19,
weight 600 (rendered as the foil key). Stars "1000+ HAPPY CUSTOMERS" in `#25D366`, 15px.
Notice "SECURE FREE SHIPPING" on `#F1F5F9`, dot `#25D366`, 12px, radius 12. Free-shipping bar:
fill `#25D366`, track `#64748B26`, pending fill `#64748B`; texts "Add any pair of boots to unlock
FREE shipping" / "FREE shipping unlocked". Recommendations "You might also like" on `#F1F5F9`,
radius 16, button `#121212`. Trust row: "100% Authentic", "Fast Delivery", "Secure Payment".

## 11. Icons available in `gicon`  [`snippets/gicon.liquid`]

keyboard_arrow_down, keyboard_arrow_up, chevron_left, chevron_right, arrow_forward, touch_app,
storefront, widgets, straighten, more, percent_discount, add, close, check, search, language,
local_shipping, bolt-fill, star-fill, autorenew, verified-fill, play_arrow-fill, favorite,
favorite-fill, chat_bubble, verified_user, send, lock, shopping_cart, undo, sports_soccer,
local_fire_department-fill.

Collection-page desktop dock icons: All boots → `storefront`, Shop by Silo → `widgets`,
Shop by Size → `straighten`, Accessories → `more`, Sale → `percent_discount` (in sale red).

## 12. Brand assets  [`assets/`]

- `oce-holo.webp` — the iridescent foil texture.
- `oce-icon-*.png` (32–512) — the "O" app icon / favicon set.
- `boot-match-mark.png` (197×240 line art) + `boot-match-fill.png` (its interior mask) — the Boot
  Match flame-and-ball logo; filled with foil (or gold for Super Like) by masking.
- `surface-fg.webp`, `surface-ag.webp`, `surface-sg.webp`, `surface-hg.webp` — ground photos
  (Firm grass, Turf, Soft grass, Hard ground) for filters and Boot Match.
- Store logo `shopify://shop_images/OCE.png` (theme setting), favicon `e_4.png`.
