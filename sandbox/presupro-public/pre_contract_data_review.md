# Pre-contract structured data review
Status: proposal only; NOT a Workbench data closure or State 6 acceptance.

Canonical Workbench sequence requires reviewed State 0–5, security/trace/flow/API gates and structured data closure before exact contracts. Existing experiment drafts have not passed these gates. Do not generate factory IR or claim closure.

## Proposed data shapes for review
- PriceMode: fixed | from | range | on_request. Conditional applicability is separate.
- PriceBounds: lower EUR amount or null, upper EUR amount or null; fixed equal endpoints, from no upper, range ordered endpoints, unknown neither. Never use zero as missing.
- PriceProvenance: approved catalog rate/material offer or explicitly labelled user assumption; catalog version, source reference, tax basis, date where applicable.
- Fact: parameter key, typed value or unknown, provenance confirmed/assumed/unknown. Requirement definition owns type, unit/options and applicability.
- Estimate: server ID, verified owner, catalog version, timestamps, expiry, proposed revision, project type, zones/items, bounded notes; no internal identity/billing fields.
- CalculationResult: estimate ID/revision, currency, known subtotal bounds, tax bounds where computable, total bounds, completeness, missing facts/unpriced items, assumptions. Distinguish incomplete from complete-but-range. Never represent partial subtotal as whole-project lower bound unless justified.
- Export: owner-bound artifact metadata, format, estimate revision, expiry; retrieval contract pending.
- QuoteHandoff: prepared text/link, revision, no automatic send.

## Decisions required before exact contracts
1. Approved catalog price basis and tax inclusion; fixed/from/range/on_request semantics; coefficients applicability/composition and discount authority.
2. Numeric representation and rounding parity with original Python, including range endpoints.
3. Catalog version retention vs immutable resolved price snapshots.
4. Aggregate replacement vs patch, stable zone/item identity, revision and retry semantics.
5. OAuth provider, token audience and identity retention; export retrieval/sharing and cleanup.
6. Complete upstream callable/dependency inventory, public data allowlist and synthetic parity plan.
7. Review State 0–5 and establish canonical Workbench case/trace artifacts if formal factory admission is selected.

## Next action
Close decisions in owner-reviewed states and run relevant Workbench checks in a checkout. Only then author exact contracts and any selected persistence/router closures. GitHub connector can read/write files but no repository-local Workbench checks were executed here. No code/data copied or deployment.
