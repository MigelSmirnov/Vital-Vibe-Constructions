# State 5 — Public APIs
Status: draft; logical operation inventory, not exact State 6 contracts. Earlier discovery and review gates remain open.

All draft operations derive owner from verified auth context, never tool arguments. MCP is a thin adapter over public HTTP API. Proposed routes below are not deployed. Catalog access also authenticated for MVP; health may be anonymous and minimal. Bound pagination, query length, payload size and item counts; support batch zones/items. No private routes, admin tools, live scraping or hosted AI.

| Operation / MCP tool | Proposed HTTP | Inputs (logical) | Outputs (logical) | Trace |
|---|---|---|---|---|
| list_categories | GET /catalog/categories | locale, page | approved categories | F02, M06 |
| search_work_rates | GET /catalog/work-rates | query, category, locale, page, optional version | matching approved rates and scope | F02, R01/R02 |
| get_work_rate | GET /catalog/work-rates/{id} | rate id, locale, version | price mode, bounds, unit, conditions, requirements, provenance | F02, M09 |
| search_materials | GET /catalog/materials | query, category, page, version | approved material offers, price basis/date | F02, M06 |
| list_packages | GET /catalog/packages | category, locale, page, version | approved packages | F02, R06 |
| get_package | GET /catalog/packages/{id} | package id, locale, version | scope, relations, requirements, prices | F02, R06 |
| get_pricing_rules | GET /catalog/rules | version, optional rate ids | units, applicable approved coefficients and tax basis | F02, R01–R07 |
| create_estimate | POST /estimates | project type, optional title, zones/items/facts, notes | server id, revision, expiry, version, draft | F03, M02 |
| list_my_estimates | GET /estimates | page | own active draft summaries | F04, R08 |
| get_estimate | GET /estimates/{id} | id | own draft and revision | F04, R08 |
| update_estimate | PATCH /estimates/{id} | id, expected revision proposed, batch changes | updated draft, revision, validation feedback | F04, R08 |
| calculate_estimate | POST /estimates/{id}/calculate | id, optional expected revision | authoritative totals, bounds, missing facts, assumptions, unpriced items | F03/F04, R04/R05 |
| delete_estimate | DELETE /estimates/{id} | id | deletion result | F07, R08 |
| export_estimate | POST /estimates/{id}/exports | id, format, revision | export metadata and authorized retrieval mechanism | F05, R09 |
| request_quote | POST /estimates/{id}/quote-handoff | id, locale, revision | prepared WhatsApp text/link, no send | F06, R09 |

Additional non-MCP surfaces: minimal GET /health; authenticated export retrieval; OAuth discovery/authorization endpoints as required by selected provider; offline catalog publication and maintenance, not public tools. Exact paths, status codes, schema, auth scopes and retrieval mechanism deferred.

## Dynamic requirements
get_work_rate/get_package expose reviewed requirement definitions. calculate_estimate returns structured missing/invalid facts per zone/item, applicability feedback, assumptions and price uncertainty. No generic mandatory questionnaire. Facts may be confirmed, assumed or unknown; AI must not invent confirmed values. Search may return multiple candidate rates, never silently select cheapest. No extra dedicated questionnaire tool until evidence warrants it.

## Mutation and calculation semantics
Batch creation/update should preserve original aggregate behavior where applicable. Exact patch vs replacement semantics, idempotency, concurrency revision, quota and expiry rules must be closed before implementation. Calculation is server-authoritative and must not silently mutate draft or reprice catalog version. Whether calculation result is persisted remains open. Export and handoff must reference the same authoritative revision and not trust model-supplied totals.

## Calculation result for missing and fixed prices

Proposed logical fields of `calculate_estimate` for one draft revision:

- `known_totals` contains currency and the net, IVA and gross amounts attributable to fully priced lines in this fixed-price case. When any required price is absent, clients label these amounts as partial.
- `complete` is false while any required line remains unresolved. A resolved zero counts as priced. Bounds, assumptions, missing facts and tax uncertainty keep their existing R05/R13 semantics. An empty list of unpriced lines alone cannot establish completeness.
- `unpriced_items` identifies each line whose applicable price remains unknown after price resolution. Each entry locates the zone and item in the returned draft revision and gives a reason. The examples use zero-based indexes scoped to that revision. The line's monetary values remain unknown. An approved zero rate yields numeric zero and no entry.

The editor and exports consume the server result for the same revision, including its completeness and affected lines. The following three projections correspond, in order, to absent, EUR 50 and explicit EUR 0 labor rates in the [two-line acceptance case](architecture/calculation-verification.md). Example monetary values are in EUR. Wire encoding is deferred.

```json
[
  {"known_totals":{"currency":"EUR","net":100,"iva":21,"gross":121},"complete":false,"unpriced_items":[{"zone_index":0,"item_index":1,"reason":"missing_price"}]},
  {"known_totals":{"currency":"EUR","net":150,"iva":31.50,"gross":181.50},"complete":true,"unpriced_items":[]},
  {"known_totals":{"currency":"EUR","net":100,"iva":21,"gross":121},"complete":true,"unpriced_items":[]}
]
```

## Errors
Proposed stable classes: invalid input, unauthenticated, not found (including foreign/expired draft to avoid enumeration), revision conflict, quota/rate limit, catalog unavailable, export failure. Missing price/requirements are normal incomplete calculation results, not necessarily transport errors. No stack traces, private data or credentials in responses.

## Upstream mapping
Existing MCP create/update/get/export and material search are adaptation candidates; upstream HTTP already has list/delete/totals and pricing catalog reads. New public ownership, requirement feedback, quote handoff, remote export retrieval and range calculation need explicit contracts. Do not copy upstream administrative, Registry, Holded or Kernel routes. Exact contract comparison and full callable inventory remain open.

No source code copied, no tests run, no deployment. This is a draft operation map, not Workbench-validated State 5 closure.
