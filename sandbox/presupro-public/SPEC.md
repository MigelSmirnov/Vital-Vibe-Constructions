# PresuPro Public — BYOAI
## Product & Architecture Specification v0.1
Status: draft / experimental; 2026-12-02. Owner review required before implementation and publication.

## 1. Product boundary
Public preliminary renovation estimating tool for lead generation for Vital Vibe Construction. Visitors connect their own AI assistant (ChatGPT first; other compatible MCP clients subject to verification). No hosted LLM, chat UI or company-funded inference. Existing customers' project access is a separate future product.

MVP: authenticated MCP, public work/material catalog, full applicable estimate lifecycle (create, list, read, edit, calculate, delete), zones/items, units, coefficients, taxes, PDF/XLSX export, user-confirmed WhatsApp inquiry, temporary storage and cleanup.
Excluded: internal project/customer data, Registry, Holded, Cabinet, Client Portal, invoices, payments, catalog administration, automatic messaging, live store scraping in the public runtime.

## 2. Source authority and discovery
The current committed PresuPro implementation is evidence of actual behavior; tests are evidence, not proof of completeness. Its existing global_spec.json is a navigation index, not an authoritative description of current behavior. Manual changes may diverge from it, including recent changes not yet pushed. Never regenerate or repair the original implementation to conform to that old spec.
Use Spec Workbench methodology (https://github.com/MigelSmirnov/spec-workbench): product boundary, domain models, rules/invariants, module responsibilities, flows, public APIs, exact contracts, notes, assembly. Follow its current authoring sequencer and relevant phase instructions; do not assume an existing PresuPro case or register one without a decision. This document is the target product brief, not assembled factory IR.
Before extraction, pin the upstream committed revision and confirm with owner whether local changes are missing. Record provenance privately if it reveals private repository details. Inspect the upstream global spec as index, then enumerate the actual tree, callables, models, API/MCP tools, schema, dependencies, tests, frontend calculation behavior and exports, including handwritten and unindexed additions. For every component record REUSE / ADAPT / EXCLUDE / NEW, evidence, rationale, dependencies, target and verification. Record spec/code discrepancies separately. Unknown behavior remains open, never silently excluded. Review inventory and data classification before copying anything from private upstream into this public repository.
Suggested discovery artifacts: UPSTREAM.md (public-safe provenance only), migration-inventory.md, discrepancy register, public data allowlist and parity test plan. Sensitive evidence stays private. No source code or production data copied during this phase.

## 3. Invariants
- Public runtime cannot access internal databases, APIs, credentials or customer records; failure cannot affect internal operations.
- All authoritative arithmetic is performed by a single Python backend calculation engine (owner-approved). Neither MCP, frontend nor LLM implements independent estimate arithmetic. JavaScript is discovery evidence only; do not port the UI. Reconcile useful frontend-only rules explicitly before adopting them.
- Every draft operation, including export and deletion, enforces verified owner scope server-side.
- Public catalog is immutable through MCP; no administrative tools.
- No internal tokens exposed to clients; no production SQLite files, real estimates, secrets, internal costs or margin data in public Git history.
- Estimates are indicative, not binding offers. Inquiry requires explicit user action.
- Preserve applicable upstream behavior; omissions require explicit rationale and review.

## 4. Data
Create clean databases from schema, never copy working DB files.
catalog.sqlite3: read-only runtime, allowlisted public selling prices, materials, units, categories, packages, rules and coefficients, catalog version and price date. Review whether rules reveal internal costs; publish only safe projections.
drafts.sqlite3: owner pseudonymous ID, estimate, zones/items, calculation inputs, timestamps, expiry, catalog version. Preserve applicable original estimate models. No required name, phone, email or exact address; minimize free text and avoid personal data in logs.
Proposed configurable defaults: 5 active drafts per owner, 7 days since last modification, 100 tool calls/day; explicit delete and scheduled expiry of drafts and exports. Define backup retention, cleanup semantics and catalog-version consistency before implementation. SQLite concurrency to be measured; Redis/PostgreSQL are alternatives if justified.

## 5. Identity
OAuth-compatible remote MCP authorization. Select provider after verifying actual platform support. Login to an AI platform alone does not establish a PresuPro identity. Derive owner from validated authorization context, never model-supplied owner_id. Validate issuer, audience, expiry and scopes. No separate full customer portal required. Provider and onboarding flow remain open.

## 6. MCP surface
Provisional tools: list_categories, search_work_rates, get_work_rate, search_materials, get_pricing_rules, create_estimate, list_my_estimates, get_estimate, update_estimate, calculate_estimate, delete_estimate, export_estimate, request_quote.
Names and schemas subject to inventory and contract review. HTTPS Streamable HTTP; verify client compatibility and distribution eligibility. Exports must be accessible to authorized users, not local filesystem paths. No arbitrary URL fetching or live price scraping in MVP.

## 7. WhatsApp
request_quote returns a prepared message and wa.me link using centralized site contact configuration, with scope summary and indicative total. User opens and sends manually. PDF attached manually or via separately approved expiring share mechanism; no owner credentials in links. No automatic transfer of draft or personal data.

## 8. Website
Register external app via content/tables/external-apps.yaml and existing Knowledge Repository/builders. Place CTA near pricing, optional dedicated information page, ES/EN/RU localization, Beta and indicative-price notice, AI-readable description. Follow architecture contracts and route activation rules. No hand editing generated site-next or llms.txt. No live CTA before connection works.

## 9. Deployment and abuse controls
Separate isolated runtime/container, preferably separate VPS; no internal network access. HTTPS, per-owner and global rate limits, bounded payload/item counts, CPU/memory limits, timeouts, export concurrency limits, cleanup, health and monitoring without draft contents or tokens. Public catalog updated via reviewed versioned publication. No deployment until review and load/security gates pass.

## 10. Acceptance
- Authenticated AI client creates, lists, edits, calculates, exports and deletes own drafts.
- Cross-owner read/write/export/delete denied even with known IDs; expired drafts and exports inaccessible and cleaned.
- Calculation parity against pinned upstream using synthetic fixtures, including rounding, tax, units and relevant edge cases.
- Catalog cannot be mutated; runtime works without internal services.
- PDF/XLSX retrieval and user-confirmed WhatsApp flow work.
- No private data/secrets in repository or deployment; public projection reviewed.
- Load test meets agreed resource budget and rejects excess safely.
- Website integration passes canonical checks and works without hosted AI.

## 11. Phases and gates
0 Discovery: pin upstream, reconcile spec index with code, inventory, classify data, owner review.
1 Extraction: approved reusable mechanics, clean schema/seeds, parity tests.
2 Runtime: identity, owner isolation, expiry, resource limits.
3 MCP: exact contracts, remote transport, client interoperability.
4 Website: configuration, localized CTA, WhatsApp, canonical checks.
5 Beta: isolated deployment, security/load tests, limited launch.
Use Workbench design states in order for new/changed contracts; do not assemble or generate from stale upstream spec. Stop at unresolved product decisions. Record actual verification and blockers in handoff.

## 12. Metrics and open decisions
Measure connections, drafts, completed estimates, exports, WhatsApp clicks, actual inquiries and orders separately, plus operating cost. Avoid collecting unnecessary personal data.
Open: identity provider, platform distribution, public price allowlist, expiry/quotas, export sharing, exact resource budget, upstream revision and unpushed changes.
Future: PresuPro Client with separately authorized project access, outside this experiment.
