---
name: oceboots-analytics
description: Answer questions about how OCEBOOTS shoppers use oceboots.com — traffic, where visitors come from, which home sections get clicked, how far people scroll, the path to checkout, what buyers did before purchasing, conversion funnel, abandoned carts. Use whenever Dylan asks an analytics, customer-journey, conversion or "what's working on the site" question, even casually ("are people using CEO's Picks?", "how did today's orders find us?").
---

# OCEBOOTS analytics Q&A

Four sources. Use the cheapest one that answers the question, combine them when it helps,
and always say which dates the figures cover. Never invent a figure; if no source has it, say so.

## 1. Shopify's own analytics (ShopifyQL) — traffic, funnel, landing pages, referrers

Through the Shopify connector (`graphql_query`; load the admin-graphql skill and its
`references/analytics.md` first). Store time zone Pacific/Auckland, currency NZD.

```graphql
{ funnel: shopifyqlQuery(query: "FROM sessions SHOW sessions, sessions_with_cart_additions, sessions_that_reached_checkout, sessions_that_completed_checkout SINCE -29d UNTIL today") { parseErrors tableData { columns { name } rows } } }
```
Useful splits: `GROUP BY landing_page_path`, `referrer_source`, `referrer_name`, `session_device_type`,
`TIMESERIES day`; sales: `FROM sales SHOW total_sales, orders GROUP BY product_title`.
Look up other dimension names with `search_docs_chunks` (api_name "shopifyql").

## 2. The journey on every order — which section sold it, the path to checkout

The theme (`assets/oce-insights.js`, cookieless, no consent prompt) writes hidden cart
attributes that carry onto the order:

| Attribute | Example | Meaning |
|---|---|---|
| `_oce_path` | `landed index from instagram.com › index › index>ceo_picks#2:nike-phantom-… › product:nike-phantom-… › product:nike-phantom-…>added › cart>checkout` | Last 30 steps: pages (`template:handle`) and clicks (`page>section#position:product-or-label`), `added` = add to cart |
| `_oce_from` | `nike-phantom-…=ceo_picks@index` | The section each item in the cart was opened from |
| `_oce_seen` | `image_hero, shop_by_silo, instagram_feed, …` | Home sections that were on screen ≥1s this session |
| `_oce_mode` | `full` / `light (EU/UK: this page only)` | EU/EEA/UK/Swiss visitors get light mode: nothing stored on their device, so the path and `_oce_from` only cover the page they added to cart on, and Clarity never loads for them. Say so when comparing regions |

Section keys are the home template's ids with `_main` dropped: image_hero, shop_by_silo,
instagram_feed, worn_by_pros, player_reels, newly_listed_fc, accessories_showcase, ceo_picks,
popular_categories, boot_match (Tinder); header/footer groups show as their own keys.

Read them with Shopify's journey summary alongside:
```graphql
{ orders(first: 50, sortKey: CREATED_AT, reverse: true, query: "created_at:>=2026-12-01") { nodes {
  name createdAt totalPriceSet { shopMoney { amount } }
  customAttributes { key value }
  customerJourneySummary { daysToConversion customerOrderIndex momentsCount { count }
    firstVisit { landingPage referrerUrl source utmParameters { campaign source medium } }
    lastVisit { landingPage referrerUrl source } }
  lineItems(first: 10) { nodes { title product { handle } } } } } }
```
Abandoned checkouts carry the same attributes: `abandonedCheckouts(first: 50, reverse: true)`
with `customAttributes`. Tally sections by order count and revenue; orders placed before the
tracker went live (or via Buy-it-now / Shop Pay express buttons that skip the cart) have no
`_oce_*` — report how many lacked it.

## 3. Umami — click counts per section (all visitors, not just buyers)

Hobby plan (no API keys), so read it through the dashboard's share link
(`https://cloud.umami.is/share/bqeUNjyiBIaHft2p`, read-only; if it stops working, sharing was
reset: ask Dylan for the new link). Website id `939e4893-87b9-4646-8270-fb038ccc426f`.
```bash
T=$(curl -s https://cloud.umami.is/analytics/us/api/share/bqeUNjyiBIaHft2p | python3 -c "import json,sys;print(json.load(sys.stdin)['token'])")
B=https://cloud.umami.is/analytics/us/api/websites/939e4893-87b9-4646-8270-fb038ccc426f
H=(-H "x-umami-share-token: $T" -H "x-umami-share-context: 1")   # both headers are needed
curl -s "${H[@]}" "$B/stats?startAt=$START_MS&endAt=$END_MS"
curl -s "${H[@]}" "$B/metrics?startAt=$START_MS&endAt=$END_MS&type=event"        # also type=path, referrer, country, device
curl -s "${H[@]}" "$B/event-data/values?startAt=$START_MS&endAt=$END_MS&event=section_click&propertyName=section"
```
Events: `section_click` {section, page, target, position, product}, `home_depth` {deepest, depth},
`add_to_cart` {page, section}. Click-through for a section ≈ its
section_click count ÷ home pageviews; reach ≈ share of `home_depth` events whose depth is at
or past it.

## 4. Microsoft Clarity — heatmaps, recordings, scroll depth, rage clicks

Installed with the Microsoft Clarity Shopify app (project `zt7rxkz07b`, app embed on in theme
settings; leave the theme's own Clarity ID setting blank so it isn't loaded twice). The app
passes Shopify's consent state to Clarity, so EU/UK visitors without consent are recorded
cookieless. Once a Data Export token is saved (host
`www.clarity.ms`, bearer). `GET https://www.clarity.ms/export-data/api/v1/project-live-insights?numOfDays=3&dimension1=URL`
— only the last 1–3 days, max 10 calls a day, so make each call count (up to 3 dimensions:
URL, Device, Source, Browser, OS, Country, Channel, Campaign). Custom tags the theme sets on
sessions: page_type, clicked_section, saw_section, added_to_cart; events `section_click:<section>`,
`add_to_cart:<section>`. For heatmaps and recordings, point Dylan to the Clarity dashboard filtered by those tags.

## Answering

- Lead with the answer in a sentence, then a short table. NZD, NZ dates.
- Small numbers (51 orders a month): give counts beside percentages and don't over-read them.
- If a question needs a source that isn't set up yet, answer what you can and say what would
  close the gap.
