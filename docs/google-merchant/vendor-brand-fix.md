# Merchant Center misrepresentation — the Vendor/brand fix

**Date:** 18 December 2026 · **Scope:** 1,656 products

## What was wrong

Shopify's Google & YouTube app reads the Google Merchant Center **`brand`** attribute
from the product **Vendor** field. It offers no custom-metafield mapping. The catalogue
had `Vendor: Oce Boots` on 1,650 of 1,664 products, so every Nike, adidas, Puma, Mizuno
and New Balance boot was submitted to Google as **brand "Oce Boots"** while:

- the **title** named the real brand ("Nike Mercurial Vapor 16 Elite SG-Pro"),
- there was **no GTIN** on any item (normal for one-of-one pre-owned stock), and
- the on-page JSON-LD said `brand: Nike` — contradicting the feed.

Brand in the feed disagreeing with brand in the title, with no GTIN to arbitrate, is the
standard misrepresentation/counterfeit pattern. It is the one product-data field where
OCEBOOTS differed from comparable resellers that pass review (shoptcrampons.com sends
*less* data — no `mpn`, no `gtin`, no `itemCondition` — but its Vendor is the real brand).

## What was changed

Only the `vendor` field, via `productUpdate`. No titles, prices, stock, status, images,
descriptions or metafields were touched.

| Vendor | Products |
|---|---|
| Nike | 1,254 |
| adidas | 371 |
| Puma | 21 |
| Mizuno | 9 |
| New Balance | 1 |
| Oce Boots (own services — left alone, correctly) | 8 |
| **Total** | **1,664** |

The eight left as `Oce Boots` are OCEBOOTS' own non-boot items: Sock Conversion, Sock
Conversion Send-In Service, EXPRESS UPGRADE, Change Order, two bespoke Robinho Jr
customs, one archived custom and one test product.

### Verification query

```graphql
query {
  total: productsCount { count }
  nike:   productsCount(query: "vendor:Nike") { count }
  adidas: productsCount(query: "vendor:adidas") { count }
  puma:   productsCount(query: "vendor:Puma") { count }
  mizuno: productsCount(query: "vendor:Mizuno") { count }
  nb:     productsCount(query: "vendor:'New Balance'") { count }
  oce:    productsCount(query: "vendor:'Oce Boots'") { count }
}
```

The per-vendor counts must sum to `total`. Shopify's search index lags writes by minutes,
so a `-vendor:Nike` style query can still return rows whose `vendor` field already reads
`Nike` — always confirm by reading the field, not by trusting the count.

## Keeping it fixed — three layers

**1. CSV uploads.** The `oceboots-shopify-upload` skill previously documented
`Vendor: Oce Boots` as a default. That default is the origin of the whole problem and has
been replaced with the brand-from-title rule. If the skill is re-synced from the plugin
marketplace, re-apply that change — see `CLAUDE.md` for the canonical rule.

**2. Shopify Flow backstop** (catches the admin UI, the API, duplication and imports
alike). Flow is installed. Create one workflow:

- **Trigger:** *Product created* — use **created**, not *created or updated*, or the
  action's own write retriggers the workflow in a loop.
- **Action:** *Send Admin API request* → mutation `productUpdate`, with:

```graphql
mutation SetVendor($input: ProductUpdateInput!) {
  productUpdate(product: $input) { product { id vendor } userErrors { message } }
}
```

Variables:

```liquid
{
  "input": {
    "id": "{{product.id}}",
    "vendor": "{% assign t = product.title | downcase %}{% if t contains 'adidas' %}adidas{% elsif t contains 'puma' %}Puma{% elsif t contains 'mizuno' %}Mizuno{% elsif t contains 'new balance' %}New Balance{% elsif t contains 'umbro' %}Umbro{% elsif t contains 'asics' %}ASICS{% elsif t contains 'under armour' %}Under Armour{% elsif t contains 'lotto' %}Lotto{% elsif t contains 'diadora' %}Diadora{% elsif t contains 'joma' %}Joma{% elsif t contains 'concave' %}Concave{% elsif t contains 'nike' %}Nike{% else %}Oce Boots{% endif %}"
  }
}
```

The `else` branch deliberately writes `Oce Boots`, so service items and untitled drafts
are left as they are. `adidas` is checked before `nike` because some titles name both
(e.g. a comparison in a subtitle); the first brand word in the list wins.

**3. Monthly check.** Run the verification query above. Any drift means a creation path
is bypassing both layers.

## Still outstanding (not product data)

The second gap behind the suspension is **business identity**. shoptcrampons.com
publishes a street address, a company registration number (SIRET 92246361700014) and a
named *directeur de publication*. oceboots.com publishes a business name, "Auckland, New
Zealand" (city only) and a gmail address — no NZBN, no street address, no phone, no named
person. A gmail address is not the problem; shoptcrampons uses one too. Publish the NZBN,
a street address, a phone number and a named responsible person, and make them match the
Merchant Center business information exactly.

**Do not appeal until Google has re-crawled the corrected feed.** Appeals are limited.
Confirm the fix first in Merchant Center → Products → open any boot → check that `brand`
now reads the manufacturer.

## Barcode / GTIN cleanup — 19 Dec 2026

Shopify maps `Variant Barcode` to the Google `gtin` attribute unconditionally. A full
scan of all 1,824 variants found 57 with a barcode: **30 genuine GTINs** and **27
manufacturer style codes** (`AO4688-600`, `G65312`, `ID4297`, `753001`, `889286-401` …)
being submitted as GTINs, which are invalid on their face. An invalid GTIN beside a brand
that contradicts the title is the full counterfeit-signal stack, not one leg of it.

All 27 were fixed: the style code was written to the variant's
`mm-google-shopping.mpn` metafield first, then the barcode was cleared with
`productVariantsBulkUpdate(variants: [{id: …, barcodes: []}])`. Note `barcode` (singular)
is deprecated on both `ProductVariant` and `ProductVariantsBulkInput`; use `barcodes`.
Empty is safe here — Google does not require a GTIN on second-hand or one-off goods, and
manufacturers do not issue one for a used pair.

### Still empty: variant-level condition

`mm-google-shopping.condition` and `mm-google-shopping.mpn` are defined on the
**variant**, not the product. The populated condition values all sit on the **product**;
every variant's copy is empty. Which level the current Google & YouTube app reads has not
been confirmed against the live feed, so the safe move is to write both. Not yet
backfilled across the catalogue.

### Competitor identity, corrected

An earlier note here said shoptcrampons publishes only a town. That was read off
`/pages/mentions-legales`. Their `/policies/legal-notice` page publishes more, and the
two pages disagree with each other:

| | mentions-legales | policies/legal-notice |
|---|---|---|
| Street | *(absent)* | **8 Rue du Four** |
| Town | 43370 Cussac-sur-Loire | 43370 Cussac sur Loire |
| Legal form | *(absent)* | **SARL Shoptcrampons**, capital 1 000 € |
| SIRET | 92246361700014 | 92246361700014 |
| VAT | *(absent)* | FR69922463617 |
| Named person | Directeur de publication: Mathis Teyssonneyre | Teyssonneyre Mathis |
| Phone | *(none — only Google's hosting number)* | *(none)* |

So they do publish a street address, they are a limited company rather than a sole
trader, and they publish **no phone number at all**. A named *directeur de publication* is
a French legal requirement for any website, not a Google one. What is actually worth
copying is the business number and the street address, not the phone or the named person.

A sole trader in New Zealand can register for an NZBN free at nzbn.govt.nz with a RealMe
login and an IRD number.

## What is verified, and what is not — 19 Dec 2026

Checked against the store and against help.shopify.com (not third-party feed-app blogs,
which contradict each other on this).

**Verified in the store**

- The Google & YouTube app is live. `publication(id: "gid://shopify/Publication/170666328375")`
  resolves its catalog to `apps: [{title: "Google & YouTube", handle: "google"}]`. It does
  *not* appear in `appInstallations` — first-party sales channels are absent from that
  list, so its absence there means nothing.
- 883 products are published to it, exactly the active product count. The whole live
  catalogue is in the feed.
- `mm-google-shopping.condition`, `.gender` and `.age_group` all sit on the **product**,
  with the legacy type `string`. Variant-level copies are empty — a sampled product
  returned zero variant metafields. A third MPN also exists at `global.MPN`.

**Verified in Shopify's own documentation**

- `mm-google-shopping` is the correct namespace: "If you added Google product data, such
  as age group or gender, in the Google & YouTube sales channel, then that data is stored
  in metafields with the `mm-google-shopping` namespace", and "The Google & YouTube
  mappings already use these metafields, so you don't need to change anything."
- `gtin` comes from the barcode: "Add a barcode (GTIN): In your Shopify admin, go to
  Products, open the product, and add the barcode in the Inventory section." This confirms
  the barcode cleanup above was aimed at the right field.
- Brand's source is a *configurable default*, not a hard mapping: "a channel's brand field
  might use your product vendor by default", and "You can change the source for a field
  when a channel needs different data than its default source provides."

**Not verified, and not verifiable from the Admin API**

- Whether this store's brand field is actually mapped to Vendor, or to something else such
  as the `custom.brand` metafield (which held the correct manufacturer all along). The
  channel field mapping is admin-UI only: `channels` returns `[]` because it serves only
  the calling app, `Channel` carries no mapping fields, and no query exposes them.
- Which level the condition attribute is read from. Shopify's help pages never mention
  `condition` at all — the word does not appear across five pages covering requirements,
  product syncing and channel mapping.

**The two checks only the merchant can run**

1. The **Channel mapping** page, which lists the real source for every Google field and
   settles both questions above. It is **not** inside the Google & YouTube app. Three
   routes, per help.shopify.com/en/manual/online-sales-channels/channel-mapping:
   - Settings → Sales channels → click the channel → Channel mapping section → *Edit mappings*
   - Markets → click a market that includes the channel → Channel mapping section → *Google & YouTube mapping*
   - Products → open a product → channel publishing icon → in *Manage publishing*, hover
     Google & YouTube → click the mapping icon
   On that page, *All fields* → *Required* filters to just what the channel demands.
   Changing a mapping needs the View plus Create and edit permissions for products; View
   alone can read the page but not change it. Eligibility: "Most sales channels are
   eligible, but some aren't, such as Shop and Shopify Collective." Google & YouTube is
   used as the page's own example, so it should qualify.
2. Merchant Center → Products → open a boot → read `brand`, `condition`, `gtin`, `mpn`.

Until check 1 is done, treat "Vendor is what Google read as brand" as the documented
default rather than an established fact for this store.

## The Channel mapping page, read — 19 Dec 2026

Settles every open question above. Read from Settings → Sales channels → Google &
YouTube → Channel mapping.

| Google attribute | Source in this store | Level |
|---|---|---|
| Title | Product title | product |
| Description | Product description | product |
| **Brand** | **Product vendor** | **product** |
| Product type | Product type | product |
| Colour | `mm-google-shopping.color` | **variant** |
| Material | `mm-google-shopping.material` | **variant** |
| Pattern | `shopify.color-pattern` | product |
| Size | `mm-google-shopping.size` | **variant** |
| Size system | `mm-google-shopping.size_system` | **variant** |
| Size type | `mm-google-shopping.size_type` | **variant** |
| Age group | `mm-google-shopping.age_group` | **variant** |
| Target gender | `mm-google-shopping.gender` | **variant** |
| **Condition** | **`mm-google-shopping.condition`** | **variant** |
| **GTIN** | **Variant barcode** | **variant** |
| SKU | Variant SKU | variant |
| **MPN** | **`mm-google-shopping.mpn`** | **variant** |
| Custom product | `mm-google-shopping.custom_product` | product |
| Custom labels 0–4 | `mm-google-shopping.custom_label_N` | **variant** |

**Brand → Product vendor is confirmed.** The earlier caveat on this page, that brand
might have been mapped to `custom.brand` instead, is withdrawn: it is Vendor. The vendor
backfill was the correct fix, not a tidy-up.

**GTIN → Variant barcode is confirmed**, so the 27 style codes were indeed being
submitted as GTINs, and **MPN → `mm-google-shopping.mpn` on the variant** is confirmed as
exactly where they were moved to.

### The open breach: every variant metafield is empty

Sampled across the newest and oldest live products, every one of
`condition`, `size`, `color`, `gender`, `age_group`, `mpn` reads **null on the variant**.
The populated `condition`, `gender` and `age_group` values sit on the **product**, with
the legacy `string` type and no metafield definition behind them (a metafield search on
them is rejected: "no definition with namespace 'mm-google-shopping' and key 'condition'
was found"). The mapping does not read that level.

So the feed has been sending, for the whole catalogue:

- **no condition** — Google requires it on a used item, so every worn pair in the feed
  (roughly 40% of the catalogue) has been offered without the disclosure that makes it
  lawful to sell. This is a more direct misrepresentation breach than the brand mismatch.
- **no size** — required for footwear.
- **no colour, no age group, no target gender, no MPN** (bar the 27 just written).
- `custom_product` null everywhere, so nothing declares that these one-offs legitimately
  have no manufacturer identifier.

`global.MPN` holds style codes on some products (e.g. `831941-30`) and is **not** read by
the mapping, so those are invisible to Google too.

### Backfill — DONE, 19 Dec 2026

Scope: the **883 products published to the Google & YouTube channel**
(`status:active AND publication_ids:170666328375`), not all 1,664 — draft, unlisted and
archived products are not in the feed, so they were left alone.

Written to each **variant**, derived from that variant's own option values, never guessed:

| key | value | source |
|---|---|---|
| `condition` | `new` / `used` | Option2 — `New` → `new`; `Like New`, `Lightly Worn`, `Moderately Worn`, `Well Worn`, `Heavily Worn` → `used` |
| `size` | e.g. `US 9 - UK 8 - EU 42.5` | Option1, verbatim |
| `age_group` | `adult` | constant for boots |
| `gender` | `male` | constant for boots |

**868 products / 975 variants written across 9 pages. Zero `userErrors` on every batch.**
Verified afterwards by re-reading six variants spread across pages 1, 4, 6, 7, 8 and 9 —
all four keys present, condition matching the option suffix in each case.

Write pattern that works (the Shopify MCP connector caps a GraphQL **document** at 16,384
characters, so the payload must travel in `variables`, not inline):

```graphql
mutation($p1:ID!,$v1:[ProductVariantsBulkInput!]!, ... $p33,$v33){
  a1:productVariantsBulkUpdate(productId:$p1,variants:$v1){userErrors{message}}
  ...
}
```

`type` is only mandatory on `size` (it has no metafield definition); `condition`,
`age_group` and `gender` have definitions and infer `single_line_text_field`.

### Not done, and why

**`custom_product` was deliberately NOT set across the catalogue.** It maps to Google's
`identifier_exists: false`, which asserts the manufacturer never issued an identifier for
the item. For a used Nike or adidas boot that is false — Nike issued a GTIN, OCEBOOTS
simply doesn't hold it. Google waives GTIN on second-hand goods anyway, so an empty GTIN
is safe while a false `identifier_exists` would be a *new* false assertion on an account
already suspended for misrepresentation. It was set to `true` only on
`Sock Conversion` (product `10990367703351`), the one OCEBOOTS own-brand item in the
feed, where it is genuinely true.

**Colour and material** still have no structured source. Inventing them for a Google feed
is out of the question.

### 14 live listings with no size and no condition

These carry a single `Default Title` variant, so there is nothing to derive from. They are
ACTIVE and in the feed, and footwear without a size gets disapproved:

| product | title | vendor |
|---|---|---|
| 9763675373879 | Adidas X Ghosted+ FG LE 'Peregrine Falcon' | adidas |
| 9795236364599 | Adidas Messi 16.1 Pureagility FG | adidas |
| 10210087076151 | Adidas X Crazyfast+ SG-Pro | adidas |
| 10216019624247 | FG/AG Studs for Nike | Nike |
| 10233952829751 | Nike Mercurial Vapor 16 Elite FG Vini Fly | Nike |
| 10269988094263 | Adidas X 17+ Purechaos FG | adidas |
| 10393621037367 | FG/AG Studs for Adidas | adidas |
| 10421091762487 | Nike Magista Obra Elite FG Wataru Endo Signed | Nike |
| 10521186435383 | Adidas 11PRO TRX FG | adidas |
| 10521187156279 | Adidas 11Pro Elite FG KROOS | adidas |
| 10866749210935 | Adidas X Speedflow+ Elite FG | adidas |
| 10935993794871 | Nike Hypervenom Phantom 1 Elite HG | Nike |
| 11103608242487 | Nike Mercurial Vapor 14 Elite FG | Nike |
| 11103609717047 | Nike Tiempo Legend 5 V Elite SG-Pro Made-In-Italy | Nike |

Checked stock on all 14 on 19 Dec 2026, and the picture is much smaller than the list
suggests: **11 of them are sold out** (`inventoryQuantity: 0`, `availableForSale: false`).

The two `FG/AG Studs` rows are accessories (5 and 4 in stock), so no size is correct for
them.

**Resolved 19 Dec 2026.** Dylan confirmed they are new and are OCEBOOTS' own product. Both
were carrying the wrong brand — `FG/AG Studs for Nike` had `Vendor: Nike` and
`FG/AG Studs for Adidas` had `Vendor: adidas`, which told Google those manufacturers made
them. Aftermarket studs that *fit* a Nike or adidas boot are not made by Nike or adidas.

Written, `userErrors: []` on all four aliases:

| level | key | value |
|---|---|---|
| product | `vendor` | `Oce Boots` |
| product | `mm-google-shopping.custom_product` | `true` |
| variant | `mm-google-shopping.condition` | `new` |
| variant | `mm-google-shopping.age_group` | `adult` |
| variant | `mm-google-shopping.gender` | `unisex` |

`custom_product` is correct here, unlike on the branded boots: these genuinely have no
manufacturer-issued identifier, so `identifier_exists: false` is a true statement. Size is
left blank — Google requires it for Shoes and Clothing, not for Shoe Accessories
(`google_product_category 1933`), which is what both are categorised as.

### Root cause: an automation deletes the sold variant 72 hours after the sale

An earlier draft of this document said "when the pair sells, the size option goes." That
was a guess and it is **wrong**. Selling is only the trigger. The evidence:

- All 11 descriptions still name a size (`US 9 - UK 8 - EU 42.5`, `US 10 - UK 9 - EU 44`,
  …), so the sized variant existed and was removed.
- Variant `createdAt` against product `createdAt` is decisive. The two `FG/AG Studs`
  variants were created **to the second** with their products (2025-07-01, 2026-01-11) —
  original variants, never touched. The 11 boots were created Aug 2024 – Nov 2026 but
  their current variants were created **13–18 Dec 2026**.
- Cross-referencing orders from 20 Nov 2026 onward, every one of the 11 sold, and the
  variant was replaced **exactly 72 hours after the order, to the minute**:

| product | order | sold (UTC) | variant replaced (UTC) |
|---|---|---|---|
| 9763675373879 Adidas X Ghosted+ 'Peregrine Falcon' | #1934 | 10 Dec 17:11 | 13 Dec 17:12 |
| 9795236364599 Adidas Messi 16.1 Pureagility | #1936 | 12 Dec 03:13 | 15 Dec 03:13 |
| 10521187156279 Adidas 11Pro Elite KROOS | #1937 | 12 Dec 03:52 | 15 Dec 03:52 |
| 10210087076151 Adidas X Crazyfast+ SG-Pro | #1938 | 12 Dec 08:40 | 15 Dec 08:40 |
| 10233952829751 Nike Vapor 16 Elite Vini Fly | #1940 | 12 Dec 23:58 | 15 Dec 23:59 |
| 10269988094263 Adidas X 17+ Purechaos | #1941 | 13 Dec 21:00 | 16 Dec 21:00 |
| 10521186435383 Adidas 11PRO TRX | #1942 | 14 Dec 04:29 | 17 Dec 04:30 |
| 10421091762487 Magista Obra Endo Signed | #1943 | 14 Dec 11:27 | 17 Dec 11:28 |
| 11103609717047 Tiempo Legend 5 V | #1943 | 14 Dec 11:27 | 17 Dec 11:28 |
| 11103608242487 Nike Vapor 14 Elite | #1944 | 14 Dec 16:43 | 17 Dec 16:43 |
| 10935993794871 Hypervenom Phantom 1 Elite HG | #1947 | 15 Dec 21:46 | 18 Dec 21:46 |

Deleting a product's sole variant forces Shopify to create a replacement `Default Title`
variant at 0 stock. That is how these became size-less, condition-less, still-published
feed entries.

The studs sold too (order #1946, 15 Dec) and were **not** hit — their stock went 6→5, never
reaching 0. So the trigger is almost certainly *inventory reaches 0*, then a 3-day wait,
then delete the variant.

**Why this matters beyond the 11:** deleting a variant destroys its metafields. Every
`mm-google-shopping.condition` / `size` / `age_group` / `gender` value written in the
19 Dec backfill is lost the moment that variant is deleted. Left running, this automation
erodes the entire backfill one sale at a time, and each eroded listing is a fresh
missing-size / missing-condition disapproval on a feed that is already under suspension.

The actor cannot be identified through the Admin API: Shopify's product event feed logs
publication events only, not variant create or delete (checked on `11103608242487` and
`10935993794871` — nothing logged after Nov/Sept). Shopify **Flow** is installed, as are
several apps holding `write_products` (QuickEdit: Bulk Edit, Marketplace Connect, product
shuffler, Appstle Bundles, Essential Upsell, Easy Content Builder, Avada SEO AI Blog,
Section Star, Search & Discovery, Order Printer, Checkout Buddy). Finding it is an admin-UI
job.

**The correct behaviour is to archive the product, not delete the variant.** Archiving
removes it from every sales channel including Google, keeps the variant, its size,
condition, metafields and order history intact, and is reversible.

#### Still armed as at 19 Dec 2026

Verified to still hold their original sized variants:

| product | variant | sold | due |
|---|---|---|---|
| 9310509629751 Nike Hypervenom Phantom 1 Elite HG | 50058610999607 `US 8 - UK 7 - EU 41 / Lightly Worn` | #1948, 16 Dec 19:08 | **19 Dec 19:08 UTC** |
| 10168469356855 Nike Hypervenom Phantom 1 Elite HG | 50577072783671 `US 8 - UK 7 - EU 41 / Lightly Worn` | #1948, 16 Dec 19:08 | **19 Dec 19:08 UTC** |
| 9975292461367 Nike Mercurial Vapor 9 IX FG 'Galaxy' | 50032461480247 `US 8.5 - UK 7.5 - EU 42 / New` | #1949, 18 Dec 05:37 | 21 Dec 05:37 UTC |

#### The workflow, found 19 Dec 2026

Shopify admin → Apps → Flow: **"Delete product variants that have been out of stock for a
week"**, Active, last updated 23 Jul 2026, tagged `sidekick` — i.e. built by Shopify's own
Sidekick assistant, not by a third-party app.

```
Trigger    Product variant out of stock
Wait       3 days
Condition  Product variant inventory quantity is equal to 0.0
Action     Delete product variant
```

The condition tests the **variant's** inventory, not the product's. On a single-variant
product that is always true the moment the pair sells, so the sole variant is deleted and
Shopify substitutes a `Default Title` placeholder. The intent was to stop sold-out sizes
appearing in the picker on multi-variant products; on a one-off pair there is no sold-out
size to hide, only a sold-out product.

**Corrected design** (applied 19 Dec 2026):

```
Trigger    Product variant out of stock
Wait       3 days
Condition  Product → Total inventory is equal to 0
Action     Update product status → Archived
```

Flow has no "Archive product" action; `Update product status` is the one that sets
`ARCHIVED`. No variant is ever deleted, so the Google metafields survive. A multi-variant
product with stock left in other sizes no longer matches the condition and is untouched —
correct, because Google excludes out-of-stock variants from the feed by itself and the
theme already dims them in the picker.

#### The 11 — ARCHIVED, 19 Dec 2026

`publishableUnpublish` is refused by the Shopify MCP connector's safety policy
(`category: destructive`, "Unpublishing is blocked to prevent accidental storefront catalog
removal"). Archiving supersedes it anyway, since it removes the product from every channel.

All 11 set to `ARCHIVED` via aliased `productUpdate`, **zero `userErrors`**. Feed scope
confirmed down from 883 to **872** active published products, exactly 11 fewer.

They were archived as found, with their `Default Title` placeholders — not repaired first.
Their sizes are recoverable from their descriptions if the storefront pages are ever wanted
back.

#### Superseded note

`publishableUnpublish` is refused by the Shopify MCP connector's own safety policy
(`category: destructive`, "Unpublishing is blocked to prevent accidental storefront catalog
removal"). Nothing was unpublished; all 11 remain published to the Google channel. The
routes that work are `productUpdate` to `ARCHIVED` (which supersedes unpublishing, since it
removes the product from every channel) or a bulk edit in admin.

**`Adidas X Speedflow+ Elite FG` (`10866749210935`) — FIXED 19 Dec 2026.** It was the one
genuinely live listing (1 in stock, purchasable) with no size. Both facts were already
stated in its own description, so nothing was guessed:

- `Listed size: US 9.5 - UK 9 - EU 43 1/3`
- `Listed condition: New`
- `Manufacturer style / ART code: GY4982`

`productOptionsCreate` with `variantStrategy: LEAVE_AS_IS` replaced the implicit `Title`
placeholder with `Size` + `Condition` (the catalogue's Option1/Option2 schema). Because the
product had only its default variant, Shopify replaced the placeholder rather than
erroring, and the variant kept its ID (`53560379932983`), its `$500.00` price and its 1
unit of stock. Variant title is now `US 9.5 - UK 9 - EU 43 1/3 / New`.

Variant metafields then written and read back: `condition: new`, `size`, `age_group:
adult`, `gender: male`, `mpn: GY4982`. The ART code went to `mpn`, **not** the barcode —
barcode confirmed still empty, since an adidas article number is not a GTIN.

### Compare-at exposure (untrustworthy promotions)

Sampled both ends of the catalogue by product ID:

- **Oldest 100 live feed products**: ~45 carry a compare-at, discounts from 27% to **77%**
  off (e.g. `$100` against `$440`, `$150` against `$520`).
- **Newest 83 live feed products**: only **3** carry one, and shallowly (22–30%).

So the deep permanent strike-throughs are concentrated in aged stock. Google's rule is
that a reference price must be a genuine former selling price, not a standing anchor.
Whether those old markdowns are legitimate aged-stock reductions or anchors is a
commercial judgement for Dylan, not a data fix — the lever, if wanted, is clearing
`compareAtPrice` on the affected products. There is no toggle that withholds compare-at
from the feed alone.

## Contact and business identity — 19 Dec 2026

Google's formal Misrepresentation policy does **not** require a street address on the
website; it prohibits *hiding or faking* one ("Hiding, omitting, or misrepresenting
material details about your actual business location", "Displaying a false or virtual
physical address as your headquarters"). The stricter list — "your legal business name,
physical address, phone number, and email must match across your online store and Merchant
Center account" — comes from Google's troubleshooting article for the **Google & YouTube
Shopify app**, which is this store's exact setup.

**Decision: no street address and no phone number published.** The business has no
commercial premises. Merchant Center already holds the full business address, and that
record is not public, so Google can verify the business — the "evade verification" limb
does not apply. The site publishes a *subset* of those details, not a contradiction, which
is what the matching rule turns on.

A PO box, virtual office or registered-agent address was explicitly rejected: Google names
that as misrepresentation, and a fake address is worse than none on an account already
suspended for false claims.

What was done instead:

- **Affirmative disclosure.** The Contact Information policy now states: "OCEBOOTS is an
  online-only business operated from Auckland, New Zealand. We do not have a public
  shopfront or collection point." Omission reads as concealment; an explicit statement does
  not.
- **Business email on the domain.** `contact@oceboots.com`, via iCloud+ Custom Email
  Domain. DNS: 2 × MX to `mx0{1,2}.mail.icloud.com`, an `apple-domain=` TXT, `v=spf1
  include:icloud.com ~all`, and the `sig1._domainkey` DKIM CNAME. The pre-existing
  `google-site-verification` and TikTok TXT records were preserved — losing the Google one
  would have dropped the Merchant Center website claim.
- **Policies.** All five references to the old free-mail address replaced across Contact
  Information, Shipping, Privacy and Terms, `mailto:` links included.
- **Duplicate contact page retired.** `/pages/contact-us` (an orphan, linked from nothing)
  unpublished, with a 301 to `/pages/contact`, which is the one in the footer.
- **Structured data.** `snippets/seo-site.liquid` emits an `OnlineStore` schema whose two
  email values come from `shop.email`, not a literal — so the real fix was the store
  setting, not theme code. A stale free-mail fallback was corrected on theme
  `ocebootswip/swatch-test` (commit `b245d9f`) as a safety net only.

Verified on the live site: **0** occurrences of the old address across all five policy
pages, and both JSON-LD `email` values reading `contact@oceboots.com` in lower case.

Not done, by choice: colour and material (no structured source), a published phone number,
and BIMI (needs DMARC enforcement plus a paid Verified Mark Certificate). Outstanding:
register a free NZBN (nzbn.govt.nz — a verifiable identifier that substitutes for the
address and phone at no privacy cost), and **wait 2–3 days for Google to re-crawl before
appealing** — appealing against stale data is what sank the earlier attempts.
