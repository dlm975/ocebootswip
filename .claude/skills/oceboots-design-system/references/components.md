# OCEBOOTS components

How the existing pieces look and behave. Open the file before building anything similar and reuse
its structure. Descriptions are condensed from each file's own doc comment.

## Contents
1. Navigation: header, menus, drill-downs, mobile dock
2. Search
3. Home page sections
4. Collection pages and filters
5. Product cards and product page
6. Cart
7. Wishlist
8. Tinder (the swipe game)
9. Patterns that repeat across components

---

## 1. Navigation

**Header menu** (`snippets/header-menu.liquid`, `assets/header-menu.js`). On collection pages, on
desktop, the menu becomes a small dock of Material icons (storefront, widgets, straighten, more,
percent_discount). Dropdowns are white rounded trays.

**Menu drawer — phones** (`snippets/header-drawer.liquid`, `assets/header-drawer.js`). The
reference for motion quality: items slide with `RETURN_TIMING = { duration: 550, easing:
'cubic-bezier(0.3, 0.7, 0.3, 1)' }`; titles slide up from where they were and the panel eases to its
new height in the same frame. The "Sale" item is the red 850-weight word (see tokens).

**Shop by Silo — brand drill-down** (`snippets/brand-drill-menu.liquid`, `assets/brand-drill-menu.js`).
Brands stacked in bold with product counts; hovering (desktop) or tapping (touch) one **blurs the
other brands** and shows its models beside it in the same name-and-count format, a little smaller.
On touch the first tap opens, the second follows the link.

**Shop by Size** (`snippets/size-drill-menu.liquid`, `assets/size-drill-menu.js`). US / UK / EU in
big bold type; pointing at one blurs the others and opens its sizes as bold numbers with small
counts. Desktop: systems in a column, sizes across the dropdown. Drawer: systems on one line, sizes
in a 3-wide grid. Sizes are read from collection titles like "US 8 - UK 7.5 - EU 41 1/3"; one
number in several collections shows once with counts added.

**Mobile dock** (`snippets/mobile-dock.liquid`). Phones only: a small floating nav at the bottom
middle with a search icon and a size icon. Search grows into a bar that glides up, the page fading
behind a white blur; Size slides up a sheet with the size drill-down. Not shown on the home page,
product pages (the floating buy bar lives there) or reading pages (guides, FAQ, policies, blog,
contact, account). Animated with Motion.

**Breadcrumbs** (`snippets/breadcrumbs.liquid`): the custom breadcrumb is used above product images.

## 2. Search

**Full-screen search** (`snippets/custom-search-overlay.liquid`, results from
`sections/search-overlay-results.liquid`). A very slightly see-through white sheet
(`rgb(255 255 255 / 0.94)`, `blur(18px) saturate(140%)`). As you type: up to 4 category suggestions
built from matching product titles ("vapor" → "Nike Mercurial", "Nike Mercurial Vapor"…), then
recommended products as white cards 2 wide. Pressing Enter shows suggestions and cards. Misspellings
are handled by `assets/search-spelling.js`. **Search results page** (`sections/search-summary.liquid`):
"You searched for", the term, and the same category suggestions above the cards.

## 3. Home page sections

- **Image hero** (`sections/image-hero.liquid`): full-width photo under a dark overlay, bold white
  heading, a line of text and buttons; the bottom fades into the next section's white. Entrance:
  the photo settles from a slight zoom, the text rises in piece by piece (Motion; skipped with
  reduced motion; everything shows if the script fails).
- **Hero finder** (`sections/hero-finder.liquid`): hero image with a floating finder panel in the
  lower quarter — pick a model, pick a size, then a button to that combination.
- **Popular categories** (`sections/popular-categories.liquid`): a small label over a stack of big
  category names in heading style, sized to fit one screen; pointing at one steps the others back
  and slides a round **iridescent arrow** (`.popcat__arrow`, foil disk) in beside it. CSS
  transitions, house timing.
- **Shop by Silo** (`sections/shop-by-silo.liquid`): a card per brand, two a row (image, name over
  it, a plus). Opening a brand widens its card to fill the row (others slide and step back), its
  image fades to white and its silos roll down in a joined panel; a silo opens its generations the
  same way. Plus turns into X; one open at a time; scrolls the opened card under the header.
  Motion, house timing.
- **Player reels** (`sections/player-reels.liquid`): tall cards of muted looping clips, player name
  in bold beside a holographic disk arrow; phones swipe, desktop side by side; clips only play on
  screen and never with reduced motion.
- **Worn by pros** (`sections/worn-by-pros.liquid`): big heading left, league logos floating in a
  close jumble right; tapping one pulls it forward onto a card with the players, photo, club,
  country and boots. A ring travels logo to logo with a "Tap a league" hint until the first tap.
  Motion.
- **Instagram feed** (`sections/instagram-feed.liquid`): "What's new on @oceboots ✓" — newest posts
  (reels too), most-liked first, as cards from "Instagram post" metaobjects; hidden until there's a
  post; trial reels not shown until shared to the feed. The 12 shown are fixed for a week (the daily
  sync picks them on Mondays into "This week's position"; like counts still update daily). Products
  linked to a post ("Products in this post" in admin) make it shoppable, Instagram-style: a 41px
  foil disk (`.oce-disk`) with the Material `sell` (swing tag) icon in the photo's bottom-right corner,
  and the photo or the circle opens them in the mini product page (`snippets/quickview-dialog.liquid`, shared with the
  wishlist). Several products show "Products in this post" first (centred title, rows: 64px photo on
  white, name 700, price 400 tabular), with a back arrow from a product to the list.

## 4. Collection pages and filters

- **Silo / brand header** (`sections/collection-silo-header.liquid`): the title in big bold type,
  then its generations in a sideways-scrolling row, newest first (from each boot's `gen:` tag).
- **Collection banner** (`sections/collection-page-banner.liquid`): only player collections keep the
  photo banner; others show the silo header.
- **Collection SEO text** (`sections/collection-seo.liquid`): a few short paragraphs under the
  products, folded to the first lines until "Read more".
- **Filters** (`snippets/list-filter.liquid` + `assets/base.css` "Collection filters"): styled like
  the header menus. Brand, Condition and Surface as names in big bold type with no tick boxes; a
  chosen one is **underlined 3px**. Size: US / UK / EU in big bold type (chosen dark, others 22%
  opacity), sizes as bold numbers with no boxes, a chosen size an **ink pill**. Desktop dropdown is a
  white tray, radius 22. Filter options animate in from script (`assets/filter-drawer-focus.js`).

## 5. Product cards and product page

- **Card** (`snippets/product-card.liquid`, `blocks/_product-card-gallery.liquid`): product photo on
  white, title 13px/700, price 12px/400, wishlist heart in the image's top-right
  (`snippets/wishlist-button.liquid`: ink outline that turns red and fills when saved). Sale: red
  "% off" on the image's bottom-left and "Sale: <price>". Quick add uses scheme 6 (green).
- **Product page**: title 27px/750; price 22px; sale shown as the `.pdp-sale` grid. Under the price
  sits the **shoebox label**, then the **Text and coin** Add to cart, then Shop Pay. A floating buy bar (`.psb`,
  `sections/pdp-sticky-buy.liquid`) appears only after scrolling past the main Add to cart. It
  matches the label: the size is an ink pill (white 750 text, the visitor's size system; "Choose
  size" until one is picked), and Add to cart is a compact Text and coin (words and a 44px coin,
  no details). The pill opens a dark `#121212` sheet: "SIZE", the US/UK/EU switch, sizes as a type
  line with the foil underline, and the other two systems as a muted hint. While no size is chosen
  the bar's Add to cart opens that sheet; a size picked there also updates the page's label. Photos: pinch to zoom in place on phones; full-screen view
  fits the photo with a 16px margin. "Trusted by the pros" sits under the trust icons in the right
  column. Add-ons (`.pa__*`) offer extras with small foil "+ Add" keys and pop up after add to cart.
- **Shoebox label** (`blocks/shoebox-label.liquid`, `<oce-shoebox>`, script `assets/oce-shoebox.js`):
  one ink `#121212` card, radius 12, white type, like the label on a boot box. No kicker word; it
  opens with a size already chosen (the one in the link, else the first available). Sizes: one
  **type line** of big numbers (750, opsz 32, tabular; 36px on phones, 48px on desktop) in the
  visitor's system, others at 22% white, the chosen one white with a 3px **foil underline**,
  sold-out struck at 12%. The chosen size slides open its other two systems stacked right beside
  it (13px, 14px on desktop; 0.55s house curve). One size: "US 10.5" big (38px phones, 48px
  desktop) with the others small under it. The **US / UK / EU switch** (white pill = chosen): on
  phones a row above the sizes; on desktop beside the sizes, left of the stamp (on its own row
  above when a pair has five sizes or more). Foot, under a white 10% hairline: a five-step
  **condition bar** (foil steps: New 5, Like New 4, Lightly Worn 3, Moderately 2, Heavily 1), the
  condition in words and, on pre-owned pairs with an actual size label photo
  (`custom.custom_actual_size_label`), "Real label" and a 54x36 thumbnail (opens the photo full
  size). Top right, overlapping the edge, the **DHL "ARRIVES ON WED 23 DEC" stamp**, a tiny "*ON AVG" in its bottom-right corner (yellow
  `#FFCC00`, red `#D40511` 3px border, tilted -8deg; date 32px on desktop, 19px on phones; the
  sizes and switch keep clear of it). It drives the product's own variant picker, which stays on
  the page hidden, so price, Add to cart, the floating bar and the URL all follow.
- **Cart shipping ribbon** (`snippets/cart-shipping-progress.liquid`): one row just under the
  drawer's "Cart" header line: "AKL ○────(truck disc) DE  FREE / Wed 23 Dec" on the foil once any boots
  are in the cart (hairline 1.5px ink, hollow start dot, ink end dot, truck in a 22px ink disc;
  date from `<oce-eta>`, DHL average). Before that it is plain white: dashed grey line, truck waiting
  at AKL, "+ Boots / ships free". Zones, cut-off and closed days in Theme settings → Cart.
- **Cart add-ons** (`snippets/cart-recommendations.liquid`): a scrolling row of tiles, two to a
  width (photo 1.8:1 cover, name 12px/650 on up to 2 lines, price 12px muted, 30px foil coin with a
  plus bottom right; an arrow when the product needs a size). No heading box, no arrows.
- **Cart drawer on phones** is a centred window, not a drawer: 48px from the top, 22px sides,
  26px radius, soft drop shadow, rises in (0.45s house curve) and fades out (0.2s). Desktop keeps
  the side drawer. Opening focuses the window itself, so the round close button is ringed only
  when tabbed to.
- **Cart drawer / page, in the label's style**: each line's size shows in the visitor's system
  ("US 8", 750) with the other two stacked small and grey beside it, then the five-step condition
  bar and word, all on one line in em of the line so the cart's fit script shrinks it as one.
  Checkout is **Text and coin**: "Checkout", the total (13px/650) with "FREE" (900) over a small
  grey "Shipping" sized to FREE's width beside it (or "Shipping at checkout"), then the foil coin.
  The separate Total / free-shipping rows above the button are hidden. Size-system visibility rules (`.sbx-s`) are
  global in `assets/base.css`.
- **Floating bar size pill**: the size ("US 11", 750) with the other two systems small and grey
  underneath ("UK 10 · EU 45", 10px/500, 55% white).
- **Free shipping on the photo** (`blocks/free-shipping-pill.liquid`, style "Stacked type"): two
  stacked words top right of the product photo, right-aligned, no background: "Shipping" (13px/600,
  50% ink; 15px on desktop) over "FREE" (30px/800, -0.045em; 40px on desktop). The old foil pill
  remains as the block's "Foil pill" style.
- **Text and coin button** (`.oce-tc` in `assets/base.css`; Add to cart block style "Text and coin";
  the mini product page's Checkout now): no box, hairlines above and below, the whole row clickable.
  The words big (up to 34px/750, opsz 32, shrinking to fit), the chosen size (13px/650 ink) and price
  (13px/400, 55%) stacked beside them at the words' height, then a 52px **foil coin** (`.oce-disk`)
  with Material `arrow_forward` straight after the text, not pushed to the far edge. Hover nudges the
  coin 4px right; press shrinks it; disabled greys the words and drops the coin. "Choose a size"
  replaces the size until one is picked.
- **Delivery estimate** (`blocks/delivery-estimate.liquid`, `<oce-eta>`): one row under the buy
  buttons in **DHL's palette** (yellow `#FFCC00` panel, red `#D40511` text; the one place these
  colours are used): Material `calendar_today` with the day number inside, "Get it by: **Wednesday**".
  Business days, NZ time: ship next business day (two after the cut-off hour), plus DHL transit days
  per country from the block settings. Computed in the browser. Off on the product pages while the
  shoebox label's stamp shows the same date (`<oce-eta>` fills `[data-wk]`, `[data-day]`,
  `[data-mon]` for the stamp).

## 6. Cart drawer

Mist background `#F1F5F9`. From the top: free-shipping status bar (green when unlocked; free
shipping depends on what the cart contains, not its value), items in white image boxes (radius 10),
green stars "1000+ HAPPY CUSTOMERS", "SECURE FREE SHIPPING" notice with a green dot,
recommendations "You might also like" with foil "+ Add" keys, trust row, and the **foil key
Checkout** ("CHECKOUT w/ FREE Shipping"). Opens automatically after add to cart. Closing it returns
to the product page, not to any add-ons popup that opened it.

## 7. Wishlist

`sections/wishlist.liquid` (page `/collections/all?view=wishlist`): saved in the browser
(`assets/wishlist.js`); each card fetched from the product so prices are in the shopper's currency
(`sections/wishlist-card.liquid`); Buy opens a mini product page (`sections/wishlist-quickview.liquid`)
in a dialog with its own scrim while the page stays still. The mini product page has the shoebox
label and a Text and coin "Checkout now" (`snippets/quickview-dialog.liquid` runs it).

## 8. Tinder ("OCEBOOTS Tinder")

`sections/boot-match.liquid` (home page), menu item in both menus
(`snippets/boot-match-menu-mark.liquid` for its iridescent logo). Visual language:
- Launcher: a foil disk coin bottom-right with the flame-and-ball logo.
- Window: white panel, radius 24; phones float 10px from the edges; desktop 400px wide centred.
  Dark scrim `rgb(6 6 6 / 0.68)` with blur 12px once settled. Opens by scaling from its centre
  (0.86 → 1, 0.45s); closes to 0.94 with a 0.2s fade. The page behind is pinned (`position: fixed`)
  so iPhone rubber-banding can't drag it.
- Header: back, the logo (foil inside black lines), title in heading type, step counter "1/4", close.
- Steps: size (same drill style as the menus, US/UK/EU), ground (three full-width photo bands with
  a slight dark overlay and bold white names), price (dual range slider over a histogram), silos
  (brand tabs in big type, rows with ticks, small picked pills). Each has "Clear all" and "Any X".
- Deck: cards with LOVE / PASS / SUPER LIKE stamps; actions undo, ✕, gold Super Like, foil love.
- Match screen: "Discount auto-applied at checkout" gold strip, glowing gold card for the Super-Liked
  boot with its discounted price and "Claim $15", liked boots 4 across, Keep swiping / View this
  boot / gold Checkout.
- Welcome: the page darkens and blurs, the flame pops in and flickers, "Play and **EARN**" (gold),
  then "SUPER LIKE = $15 NZD OFF" (amount in the shopper's currency, rounded down to a clean
  figure), email sign-up with the consent line, then "Super Like UNLOCKED".

## 9. Patterns that repeat

- **Blur the siblings** to focus one choice (drill menus, size systems, Tinder size step).
- **Big bold type as the control** instead of boxes and checkboxes (menus, filters, silos).
- **Ink pill = selected** (sizes, variant pills); underline = selected text option.
- **Counts** beside names in a small muted size.
- **Rounded white cards on a mist or dark ground** for products.
- **Foil on the one most important action**, never on decoration.
- **White sheet + blur** for search; **dark scrim + blur** for immersive modes (Tinder).
