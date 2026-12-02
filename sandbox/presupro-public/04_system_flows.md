# State 4 — System flows
Status: draft; earlier state gates remain open.

## F01 Connect
Visitor follows website CTA to supported AI client, explicitly connects app and completes OAuth. Server validates identity and establishes owner context. Unsupported platform or failed auth yields clear error; no draft created.

## F02 Discover and collect
User describes renovation in own chat; optional plans/photos are processed by their AI, not uploaded to our runtime by default. AI searches catalog, retrieves work scope and reviewed requirement definitions. Server returns applicable rates, missing parameters and unresolved conditions. AI asks only relevant questions, supplies structured facts and marks assumptions. User may correct facts in any order. No fixed questionnaire. Trace M06/M09, R01/R02/R03.

## F03 Create and calculate
Authenticated user creates draft; server allocates ID, binds owner and catalog version, validates zones/items and limits. Resolve prices from approved catalog; preserve source and uncertainty. Python calculates totals and returns missing requirements, unpriced items, assumptions and indicative totals. No silent zero or invented price. Partial draft allowed. Trace M02–M05, R04–R08.

## F04 Iterate and resume
List own active drafts; retrieve by scoped ID. Update facts, quantities, zones and materials; recalculate. Reject unauthorized or expired drafts. Revision/concurrency and catalog repricing policy pending. Update expiry only under agreed policy. Never overwrite another user's draft.

## F05 Export
User requests PDF/XLSX. Server validates owner, resolves authoritative revision/totals, renders public data and returns authorized retrieval mechanism. Include uncertainty and indicative notice. No internal paths or credentials. Limit concurrent exports and expire artifacts.

## F06 Quote handoff
User requests company quote. Server prepares WhatsApp link and summary using centralized contact config. User opens WhatsApp and sends manually; attachment manual or separately approved share mechanism. No automatic transfer or CRM creation.

## F07 Delete and expire
Owner explicitly deletes draft or scheduled maintenance expires it. Deny subsequent access, clean related exports and metadata per retention policy. Backup policy pending.

## F08 Publish catalog
Offline operator reviews public allowlist, validates fields, relations, price modes and requirements, publishes versioned read-only artifact. No runtime upstream connection. Existing drafts must not silently change prices.

## F09 Fail safely
Invalid input, missing data, auth failure, quota, overload, unavailable catalog or export failure return explicit bounded errors. No private fallback, no internal service calls, no misleading complete total.

## Evidence and open gates
Static inspection: source seed has conditions arrays for 10 of 58 services and all 8 coefficients; package conditions absent in that seed. Structured predicate support not established. Requirements schema, exact contracts, auth provider, sharing and concurrency remain open. No tests run, no source/data copied, no deployment.
