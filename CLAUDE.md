# OCEBOOTS — repo rules

## Product Vendor is the manufacturer, never "Oce Boots"

This store's Channel mapping page was read on 19 Dec 2026 and **confirms**: Google's
**`brand`** attribute is sourced from **Product vendor**. Not a metafield, not an
in-channel field — the Vendor field. A Nike boot carrying `Vendor: Oce Boots` tells
Google that the brand *is* Oce Boots,
while the title says Nike and no GTIN is present — the canonical
**misrepresentation / counterfeit** signature, and the reason this account's Merchant
Center appeals kept failing. On 18 Dec 2026 all 1,656 boot listings were rewritten from
`Oce Boots` to their real manufacturer.

Allowed Vendor values, taken from the title:

`Nike` · `adidas` (lower-case `a` — Shopify compares case-sensitively) · `Puma` ·
`Mizuno` · `New Balance` · `Umbro` · `ASICS` · `Under Armour` · `Lotto` · `Diadora` ·
`Joma` · `Concave`

`Oce Boots` is correct **only** for OCEBOOTS' own non-boot items (Sock Conversion,
EXPRESS UPGRADE, Change Order, bespoke custom builds, replacement studs). If a title names
no brand and the item is not an OCEBOOTS service, ask rather than guessing.

**A brand named in a title is not automatically the Vendor.** `FG/AG Studs for Nike` is an
OCEBOOTS aftermarket part that *fits* Nike boots; it carried `Vendor: Nike`, which told
Google that Nike manufactured it — the same misrepresentation signature as the boots.
Corrected to `Oce Boots` on 19 Dec 2026, along with `FG/AG Studs for Adidas`. Read the
title as "for X" versus "is an X" before setting Vendor.

This applies to every creation path: CSV import, Admin API, the admin UI, and product
duplication. The `oceboots-shopify-upload` skill carries the same rule; a Shopify Flow
workflow (see `docs/google-merchant/vendor-brand-fix.md`) is the store-side backstop.

## Google feed hygiene

**The feed reads VARIANT metafields, not product ones.** Confirmed from the Channel
mapping page. Condition, size, colour, material, size system, size type, age group,
target gender, MPN and all five custom labels are read from
`mm-google-shopping.<key>` on the **variant**. Only Pattern and Custom product are read
from the product. Writing any of these at product level puts them somewhere the feed
never looks.

- Worn boots must carry `mm-google-shopping.condition: used` **on the variant**. Never
  flag a worn pair new, and never leave it blank — Google requires condition on a used
  item, so blank is a breach on a worn boot, not a neutral omission.
- Backfilled 19 Dec 2026: `condition`, `size`, `age_group`, `gender` written to every
  variant of the 883 products in the Google feed (868 products / 975 variants). Derive
  these from the variant's own option values — Option1 is the size verbatim, Option2 the
  condition — never from the title and never by guessing.
- Do **not** set `mm-google-shopping.custom_product` on branded boots. It means Google's
  `identifier_exists: false`, i.e. "the manufacturer issued no identifier", which is false
  for a Nike or adidas boot whose GTIN we merely don't hold. Google waives GTIN on
  second-hand goods, so a blank GTIN is safe; a false `identifier_exists` is a fresh
  misrepresentation. It is correct only on OCEBOOTS' own non-boot items.
- Do not reintroduce `product.vendor` as the storefront brand source — the product page
  JSON-LD comes from Shopify's native `| structured_data` filter in
  `sections/product-information.liquid`, which is already correct.
