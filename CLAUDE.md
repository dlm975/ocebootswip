# OCEBOOTS — repo rules

## Product Vendor is the manufacturer, never "Oce Boots"

Shopify's **Google & YouTube** app takes the Google Merchant Center **`brand`**
attribute from the product **Vendor** field *by default*. That default is configurable:
the channel's **Channel mapping** page can point the brand field at another source,
including a metafield, so check it there before assuming. A Nike boot carrying
`Vendor: Oce Boots` tells Google that the brand *is* Oce Boots,
while the title says Nike and no GTIN is present — the canonical
**misrepresentation / counterfeit** signature, and the reason this account's Merchant
Center appeals kept failing. On 18 Dec 2026 all 1,656 boot listings were rewritten from
`Oce Boots` to their real manufacturer.

Allowed Vendor values, taken from the title:

`Nike` · `adidas` (lower-case `a` — Shopify compares case-sensitively) · `Puma` ·
`Mizuno` · `New Balance` · `Umbro` · `ASICS` · `Under Armour` · `Lotto` · `Diadora` ·
`Joma` · `Concave`

`Oce Boots` is correct **only** for OCEBOOTS' own non-boot items (Sock Conversion,
EXPRESS UPGRADE, Change Order, bespoke custom builds). If a title names no brand and the
item is not an OCEBOOTS service, ask rather than guessing.

This applies to every creation path: CSV import, Admin API, the admin UI, and product
duplication. The `oceboots-shopify-upload` skill carries the same rule; a Shopify Flow
workflow (see `docs/google-merchant/vendor-brand-fix.md`) is the store-side backstop.

## Google feed hygiene

- Worn boots must carry `mm-google-shopping.condition: used`. Never flag a worn pair new.
- Do not reintroduce `product.vendor` as the storefront brand source — the product page
  JSON-LD comes from Shopify's native `| structured_data` filter in
  `sections/product-information.liquid`, which is already correct.
