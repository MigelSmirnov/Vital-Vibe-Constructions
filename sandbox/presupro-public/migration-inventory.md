# Phase 0 — initial migration inventory
Status: preliminary, not approved for extraction. 2026-12-02.

Upstream revision pinned privately in the discovery session; public repository intentionally omits private repository URL, commit and detailed internal evidence. Owner confirmed recent commits are available. No upstream files copied. Inventory is file-level coverage, not completed callable/dependency audit.

## Disposition register
REUSE = candidate for behavioral reuse; ADAPT = changed boundary; EXCLUDE = proposed out of scope; REVIEW = unresolved. Every decision remains subject to source inspection and publication review.

| Component group | Disposition | Reason / verification |
|---|---|---|
| Estimate calculation service | REUSE/ADAPT | Preserve arithmetic; separate persistence and internal identity imports; parity fixtures |
| Core models | ADAPT | Public projections, owner scope, remove billing/identity fields |
| HTTP routes and entrypoint | ADAPT | Explicit allowlist, authenticated draft lifecycle |
| Configuration | ADAPT | Clean independent runtime; no internal URLs or tokens |
| Seed and import scripts | ADAPT | New database from reviewed allowlist only |
| Storage connection, schema, mappers | ADAPT | Separate catalog/drafts, owner and expiry, migrations |
| Estimate storage | ADAPT | All reads/writes/deletes scoped to owner |
| Materials, prices, stores storage | ADAPT | Public read-only projections |
| Pricing catalog and seed storage | ADAPT | Explicit field allowlist, versioning |
| Storage maintenance | ADAPT | Retention and resource controls |
| Material service | ADAPT | Search/read only |
| Export service | ADAPT | Public totals, authorized retrieval, expiry |
| External store search, price adapters and refresh | REVIEW | No live scraping in MVP; assess cached alternatives |
| Internal integrations and billing/invoicing | EXCLUDE | No internal systems or invoices |
| MCP server and documentation | ADAPT | Remote transport, scoped tools, no admin operations |
| Hosted chat sidecar | EXCLUDE | User brings AI |
| Frontend calculation engine and pricing logic | REVIEW | Compare with backend before excluding UI |
| Other frontend HTML/JS/docs | REVIEW | UI excluded, inspect for hidden domain rules |
| Catalog seeds, imports and prototype data | REVIEW | Never copy blindly; public classification first |
| Prototype scripts/adapters/tests | REVIEW | Identify behavior not present in backend |
| Existing spec and architecture policy | REVIEW | Navigation only, not current behavior authority |
| Existing discovery documents | REVIEW | Evidence only; no private content copied |
| Calculation, pricing, API and hygiene tests | ADAPT | Synthetic fixtures and parity |
| Integration, invoicing, hosted chat tests | EXCLUDE/REVIEW | Excluded functionality; inspect shared assumptions |
| Frontend tests | REVIEW | Preserve domain rules if present |
| New auth, expiry, quotas, WhatsApp and public delivery | NEW | Exact contracts and negative tests required |

## Observed behavior to preserve
Quantity normalization, waste, per-line discount, labor/material separation, per-line margin calculation, item-level tax override, tax breakdown and intermediate rounding. Public selling prices must not expose internal margin inputs. Missing effective price currently can yield zero; public contract must distinguish unknown/unpriced from genuine zero and avoid misleading totals. Existing estimate persistence needs owner-scoped operations; identifier knowledge is insufficient authorization.

## Spec/code reconciliation
The old index contains 25 module paths and 19 model entries. Current implementation contains additional modules and models, including handwritten MCP and frontend surfaces outside the original module index. Do not regenerate from the old index. Detailed private file/callable delta remains to be completed.

## Gate before extraction
Complete per-file and callable inventory, import/dependency graph, frontend/backend parity, public data classification, export inspection, auth provider decision and synthetic parity fixtures. Review exclusions with owner. No production data, private code, credentials or sensitive evidence in public Git. No tests run in this documentation-only session. No deployment.
