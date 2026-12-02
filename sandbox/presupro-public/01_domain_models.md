# State 1 — Domain models
Status: draft, owner review pending. Discovery not closed. No code generation authorized.

## M01 Owner
Pseudonymous server-issued owner_id bound to verified issuer/subject. No required name/email/phone. Identity provider and mapping retention remain open. Owner identity never accepted from model tool arguments.

## M02 Estimate
Preserve aggregate Estimate -> EstimateZone -> EstimateItem. Retain id (server-generated), project_type, zones, created_at, updated_at, iva_percent, bounded notes. Remove required client_name (optional non-identifying draft title is proposed), client, invoice_ref, registry_project, locked and internal project_id. Adapt status to draft lifecycle; no accepted/invoiced semantics. Add owner_id, expires_at, catalog_version. Consider revision for concurrent updates; decision open. Expiry is server-controlled. Public requests cannot set owner, expiry or internal status.

## M03 EstimateZone
Retain name, area_m2, wall_m2, items. Validate finite nonnegative dimensions. Stable zone/item IDs are a proposed improvement, not an upstream fact; decide after update-contract review.

## M04 EstimateItem
Retain type (material/labor/other), name, material_id, qty, unit, unit_price, source_store where public, waste_percent, iva_percent, discount_percent. Add proposed work_rate_id/package reference and explicit price provenance and missing-price state. Public selling price replaces internal cost-plus-margin inputs; do not expose margin_percent or permit arbitrary model overrides to masquerade as catalog prices. User-provided prices, if supported, must be labelled separately. Define tax basis and rounding before parity. Preserve upstream arithmetic in Python; no independent JS/MCP arithmetic.

## M05 EstimateTotals
Retain labor/material subtotals, taxable subtotal, IVA total/breakdown, grand total, currency EUR, discount total, with explicit completeness and unpriced item references. Internal margin_total is not public. Define public subtotal semantics and parity against equivalent selling-price inputs; do not claim exact parity until fixtures pass.

## M06 Public catalog
CatalogVersion, Unit, Category, WorkRate, Package, Coefficient, Material, optional public Store/ProductOffer. Explicit positive field allowlist, not generic dict serialization. Preserve applicable IDs, units, localized titles/descriptions, public price ranges, price mode, tax inclusion, labor/material inclusion, scope inclusions/exclusions, conditions and approved package relationships. No internal cost, margin or unapproved tier fields. All referenced entities must be published or references explicitly removed with review. Price offers carry source/date and tax basis where known. No raw scrape payloads or error internals.
Observed upstream public filtering is visibility filtering, not field-level confidentiality; categories/coefficients also need review. Never expose upstream catalog endpoints directly. New catalog database contains only reviewed public projections.

## M07 Export
Owner-bound export id, estimate id/revision, format, created_at, expires_at, storage locator internal only. Authenticated retrieval, deletion/expiry; sharing policy open.

## M08 Quote handoff
Prepared WhatsApp message and link, user action required. No automatic transfer or CRM record. No secrets in URL.

## Persistence proposal
catalog.sqlite3: read-only published catalog versions; drafts.sqlite3: owner mapping, estimate aggregate, export metadata. Preserve aggregate JSON representation where appropriate; no legacy duplicate columns or internal migrations required for clean schema. Physical schema, indexes, atomicity and cleanup are later contracts. Decide whether to retain historical catalog versions or snapshot resolved public prices so updates do not silently reprice existing drafts.

## Model coverage
Upstream money, material/store/product/price snapshot models: adapt public projections. Estimate/zone/item/totals and create/update requests: adapt. Client, invoice reference, invoicing preview, registry snapshot and catalog mutation requests: exclude. Health/error/list wrappers: review at API state. Store search models and raw price results: review, no live scraping in MVP. Full callable/model trace and data classification remain open.

## Review gates
Confirm public price basis (fixed/range/unknown, tax inclusion), allowed discounts, user-supplied prices, catalog revision semantics, draft lifecycle and identity retention. Validate against upstream tests with synthetic fixtures. No production data copied, no tests run, no deployment.

## Owner decision — mixed pricing
Approved: combine fixed rates and conditional ranges; no universal per-m2 rate for a heterogeneous work category. Tile installation is an example where actual price depends on tile and execution conditions. Catalog must preserve price_mode, applicable conditions, scope and approved coefficients; exact rate selection and unresolved-condition behavior belong to State 2. Do not invent rates or coefficients. The owner's examples are not approved catalog entries. Numeric values and tax basis require reviewed catalog evidence.

## M09 Dynamic requirements collection (owner agreed)
Preserve descriptive catalog conditions; add reviewed structured requirement definitions only where necessary. Proposed fields: stable parameter key, localized prompt/description, value type, unit/options, applicability and required-for-resolution flag. Draft facts distinguish user-confirmed, inferred/assumed and unknown values; preserve provenance and allow correction. Missing requirements are returned by server, not invented by model. Exact schema and predicate semantics remain open. No universal questionnaire or hosted chat.
