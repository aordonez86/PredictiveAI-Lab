# Retail catalog and price contract

## Provider policy

Scope & Haul uses an adapter only when the retailer supplies an API, affiliate
feed, licensed file or written authorization for the intended use.

| Provider | Supported path | Frequency label | Deployment requirement |
|---|---|---|---|
| Lowe's | Official partner Product Catalog and search APIs | `live_partner_api` | Approved organization, partner ID and access token |
| The Home Depot | Official affiliate product feed normalized locally | `daily_affiliate_feed` | Affiliate acceptance, feed access and normalization job |
| Other retailer | Written-authorized normalized feed or quote | `manual_quote` | Documented permission and source timestamp |
| Committed demo | Generated local candidates | `synthetic` | No credentials |

The Home Depot affiliate FAQ states that its program provides a daily product
data feed. Its terms also restrict extracting or scraping product information in
connection with downstream sales. The integration therefore uses the authorized
feed and does not call undocumented site endpoints.

The daily affiliate feed is treated as national or online evidence unless its
own row or file metadata explicitly declares a store and ZIP code. A requested
Ocala store never supplies missing locality metadata. Store-level attribution
therefore remains empty when the feed does not establish it.

Lowe's Developer Hub documents partner access to product catalog, local pricing
and inventory by store or ZIP code. The adapter sends the partner ID and bearer
token from server environment variables. Browser code never receives those
credentials.

Floor & Decor's published terms prohibit automated collection without separate
permission. It can enter through `authorized-feed` only after that permission is
documented.

## Ocala presets

The user interface includes retailer identifiers from official store pages.

| Retailer | Store | Address |
|---|---|---|
| The Home Depot | 0253 | 3300 SW 35th Terrace, Ocala, FL 34474 |
| Lowe's | 0440 | 3535 SW 36th Ave, Ocala, FL 34474 |
| Lowe's | 1855 | 4600 E Silver Springs Blvd, Ocala, FL 34470 |
| Lowe's | 2753 | 7575 SW 90th Street, Ocala, FL 34476 |

ZIP code and store fields remain editable for projects elsewhere in Florida.
Leaving a store ID empty requests ZIP-level results when the provider supports
that mode. The third provider accepts a separately authorized Florida retailer
feed through the same evidence contract.

## Normalized offer

Every adapter returns the following evidence before ranking.

```json
{
  "requirementId": "toilet",
  "provider": "lowes",
  "retailer": "Lowe's",
  "productId": "retailer-product-id",
  "title": "product title",
  "priceCents": 18999,
  "currency": "USD",
  "storeId": "0440",
  "zipCode": "34474",
  "inStock": true,
  "stockQuantity": 4,
  "coverageQuantity": 1,
  "coverageUnit": "each",
  "packQuantity": 1,
  "soldUnit": "each",
  "productUrl": "https://retailer.example/product",
  "observedAt": "2026-12-20T12:00:00.000Z",
  "sourceKind": "live_partner_api",
  "matchScore": 0.8
}
```

The estimator extends a price only when the offer declares compatible package
coverage or sold units. It excludes weak title matches and future-dated
observations, prioritizes current evidence, then ranks technical match before
extended price. Product, stock and checkout confirmation complete the purchase
decision.

## Home Depot and authorized-feed file

`HOME_DEPOT_FEED_PATH` and `AUTHORIZED_RETAIL_FEED_PATH` point to local JSON
files with a top-level `generatedAt` and `offers` array. Optional top-level
`storeId` and `zipCode` fields may document a feed-wide locality. Each offer may contain
`productId`, `title`, `price` or integer `priceCents`, `storeId`, `zipCode`,
`inStock`, `stockQuantity`, coverage fields, sold unit, URL and observation
time. Files are limited to 10 MB and are never served directly.

## Freshness

- Live partner offers become stale after two hours in the reporting layer.
- Daily affiliate offers become stale after 36 hours.
- Authorized manual quotes become stale after seven days.
- Synthetic candidates remain labeled synthetic regardless of age.

Five-minute server caching limits partner traffic. The response reports cache
state and independent provider errors.

## Taxes and checkout

The planner reports material subtotal before tax, delivery and labor. Florida's
Department of Revenue identifies the delivery county as relevant to the local
surtax. Its Marion County publication reports a 7.5 percent combined rate from
January 1, 2025. Scope & Haul leaves tax outside the automatic subtotal because
county, delivery location, item-level surtax limits and exemptions require a
transaction-specific calculation.

## Primary sources

- [The Home Depot Affiliate Program FAQ](https://www.homedepot.com/c/SF_MS_Affiliate_Program_FAQs)
- [The Home Depot Terms of Use](https://www.homedepot.com/c/Terms_of_Use)
- [Lowe's Developer Hub](https://developer.lowes.com/)
- [Lowe's Product Catalog documentation](https://developer.lowes.com/portal/business-components/Product%20Catalog/)
- [Floor & Decor Terms and Conditions](https://www.flooranddecor.com/policies/terms.html)
- [The Home Depot Ocala store 0253](https://www.homedepot.com/l/Ocala/FL/Ocala/34474/253)
- [Lowe's Ocala store 0440](https://www.lowes.com/store/FL-ocala/0440)
- [Florida Department of Revenue discretionary sales surtax](https://floridarevenue.com/taxes/taxesfees/Pages/discretionary.aspx)
- [Florida DOR Marion County surtax update](https://www.floridarevenue.com/taxes/tips/Documents/TIP_24A01-18.pdf)
