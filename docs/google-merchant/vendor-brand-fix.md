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
