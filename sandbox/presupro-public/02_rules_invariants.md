# State 2 — Rules & Invariants
Status: draft; mixed pricing and single Python authority owner-approved. Other rules proposed pending review. Discovery remains open.

## R01 Pricing modes
Preserve upstream from and range semantics. Proposed fixed and on_request additions; conditional applicability is orthogonal to mode, not necessarily another enum. from is a lower bound, never a guaranteed total. range requires valid ordered endpoints. fixed requires an approved rate and matching conditions. on_request has no numeric price. Never invent rates or coefficients. Invalid catalog data fails publication or is explicitly quarantined.

## R02 Applicability
Match approved work rate to unit, scope, material/format, execution conditions and relevant coefficients. Ask for missing facts; do not silently select cheapest rate. Conditions may remain descriptive until machine-readable predicates are reviewed. Only approved applicable coefficients may be used; composition, order and exclusions require explicit contracts. Do not infer universal tile rates.

## R03 Price provenance
Each item distinguishes catalog rate, approved material offer, user assumption and unknown. Store catalog version and resolved public price/tax basis. No internal cost or margin disclosure. User assumptions cannot be represented as company quotes. Public price basis and tier allowlist require owner review.

## R04 Calculation authority
Python backend alone computes totals. Preserve upstream quantity/waste, discounts, tax override, labor/material separation and intermediate rounding where applicable. Public selling price replaces internal margin inputs; compare equivalent inputs using synthetic parity fixtures. Exact discount permissions and tax treatment remain open. No double IVA; do not assume eligibility for reduced rates.

## R05 Uncertainty
Distinguish exact, bounded range, lower bound and unpriced. Aggregate bounds only for compatible known inputs; missing upper bound stays unknown, not zero. Missing price/quantity or unresolved applicability must be visible. Partial totals explicitly labelled and never presented as complete quote. No invented midpoint. Exact aggregation and rounding contracts deferred.

## R06 Scope and packages
Preserve inclusions/exclusions, labor/material flags and units. Do not double-count package components or included materials. Package decomposition and coefficient references must resolve against approved catalog. Missing references block publication or require explicit reviewed removal.

## R07 Catalog publication
Clean positive allowlist of public fields and records, including nested relations. Visibility flags alone insufficient. No private cost/margin fields, raw scrape payloads or internal identifiers that expose sensitive data. Validate ranges, units, references, tax basis, localized text and version. Read-only runtime. Catalog updates cannot silently reprice drafts; choose snapshots or version retention before implementation.

## R08 Draft lifecycle
Server-generated ID and verified owner scope for every operation. No model-controlled ownership, expiry or official status. Proposed 7-day inactivity expiry, 5 drafts, 100 calls/day; configurable and subject to load tests. Explicit delete and expiry cover exports; backup retention to be defined. No required contact details. Concurrency policy pending.

## R09 Export and inquiry
Exports reflect authoritative calculation and uncertainty, catalog date/version, indicative status and assumptions. Authorized retrieval only. WhatsApp link prepared by server, user sends manually. No secret in URL, no automatic data transfer.

## R10 Isolation and resource limits
No Registry/Holded/internal API or DB access, no hosted AI, no admin catalog tools. Bound payloads, rate and concurrency; global overload protection. No draft contents or tokens in logs. Failure isolated from internal operations.

## Verification and open gates
Synthetic fixtures: fixed/range/from/on_request, invalid bounds, missing prices, unit mismatch, coefficient applicability, package double counting, IVA basis, rounding, cross-owner access, expiry and overload. Upstream seed and frontend display inspected statically; no runtime tests or data publication. Exact pricing modes, conditions schema, coefficients composition, tax/discount policy and public catalog content require review before State 6. No source code transferred.

## R11 Owner-approved price authority (2026-12-02)
Users MAY supply their own material prices. The server MUST label these as user-provided, not verified company prices, in calculations and exports. Company work rates MUST originate exclusively from the approved public catalog and applicable approved rules. The model MUST NOT override company labor rates or invent coefficients. If no applicable work rate exists, return unresolved/on_request rather than fabricate a company price. User material inputs require unit, currency/tax basis and finite nonnegative amount validation; exact schema remains open. This decision resolves user material price permission, not discount authority or tax policy.

## R12 Owner-approved discount authority
Preserve discount calculation capability. Public callers cannot assign discounts to company work rates. Company promotions must originate from approved published catalog rules. User-provided material prices may reflect store discounts, labelled as user-provided; do not apply a discount twice to an already discounted price. Validate discount bounds and define exact calculation order in contracts. No change to internal PresuPro. Tax policy remains open.

## R13 Owner-approved public IVA policy
Default indicative company work calculations to standard Spanish IVA 21%. Potential reduced 10% treatment is informational pending company confirmation of statutory eligibility; public callers cannot select reduced or zero tax arbitrarily. Preserve internal calculation capability for multiple rates. Each price records included/excluded/unknown tax basis; never add IVA twice or silently assume unknown basis. Exports distinguish net, IVA and gross, including uncertainty where tax basis is unknown. User-supplied material prices retain their declared tax basis. Exact normalization and rounding contracts and legal eligibility review remain pending. This is product policy, not a determination of tax eligibility.

## R14 Owner-approved price snapshot and explicit repricing
Existing drafts MUST NOT silently reprice after catalog publication. Persist immutable resolved public price snapshots with source, catalog version, conditions, unit, tax basis and applied approved rules sufficient to reproduce the calculation. Notify owner when newer catalog is available; allow explicit preview and confirmation of repricing, including unresolved/removed rates and changed conditions. Preview does not mutate draft; confirmation must bind to revision and catalog version. Old prices are indicative, not a company price guarantee. New or changed items must resolve against an explicitly identified pricing basis; mixed-version handling and snapshot sufficiency remain contract decisions. No indefinite historical catalog retention assumed.

## R15 Owner-approved MVP limits and retention
Free public MVP. Configurable defaults: seven days of draft inactivity, five simultaneous active drafts per verified owner, 100 MCP calls per owner per day. Server-side PDF/XLSX artifacts expire no later than their parent draft and are deleted with it; downloaded copies are outside server retention control. Qualifying activity, daily quota window, atomic enforcement, cleanup cadence and backup retention require exact contracts. Apply global overload protection independently of per-owner limits. Defaults are approved product policy, not validated capacity; load tests required before release.

## R16 Owner-approved federated sign-in
Offer Google and Microsoft sign-in without separate local password registration. Use a standards-compliant OAuth authorization server for MCP access, with federated identity via OIDC or equivalent verified provider identity. Bind pseudonymous owner to verified issuer/subject, never email alone or AI-supplied identity. Validate access token issuer, audience, expiry and scope; do not pass upstream provider tokens through as PresuPro access tokens. Same verified account may resume its own drafts across supported AI clients; no automatic cross-provider account linking. No required phone/address, Registry creation or marketing enrollment. Provider/broker selection, client compatibility, token lifecycle, identity mapping retention and privacy review remain technical gates. No implementation or provider configuration performed.

## R17 Owner-approved manual quote handoff
Prepare WhatsApp message/link and allow user to download PDF for manual attachment and sending. No automatic transfer to Registry, CRM or company messaging. No required contact details before handoff; identity provider processing is separate. Contact config and privacy-safe message contents require implementation review.

## Open review — R15 quota sizing
Owner questioned whether 100 MCP calls/day suffice. Keep current approved default until revised decision. Proposed 500 calls/day, separate 20 exports/day, configurable burst/concurrency/global protection and batch operations. Numbers are estimates, not measured capacity. Load test and usage metrics without draft content required.

## R18 Owner-approved revised quota (supersedes R15 daily call default)
Use configurable default 500 MCP tool calls per verified owner per day, with separate proposed/approved-in-context export ceiling of 20 per day. Retain five active drafts and seven-day inactivity retention. Batch catalog lookups and aggregate updates to reduce calls. Enforce quotas at authoritative service boundary so HTTP access cannot bypass them; exact counting, burst/concurrency and retry policy pending. Global overload protection remains mandatory. Capacity not measured; validate with load tests. The R15 100-call value is historical and no longer current.
