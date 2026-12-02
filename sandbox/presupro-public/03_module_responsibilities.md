# State 3 — Module responsibilities
Status: draft; not closed. State 0/1/2 review and Discovery gates remain open. Logical module names, not final filesystem contracts.

## `models`
### Trace inputs
- M01–M08
Own public typed domain records and validation shape. No IO, private billing/registry types or transport dependencies. ADAPT upstream models.

## `calculation`
### Trace inputs
- M04
- M05
- R01–R06
Own authoritative Python arithmetic, price uncertainty aggregation and rounding. Pure inputs/results; no database, network or auth. EXTRACT/ADAPT upstream estimate totals helpers; existing service imports persistence so cannot reuse whole module unchanged. Preserve applicable arithmetic; new range semantics need contracts.

## `catalog`
### Trace inputs
- M06
- R01–R03
- R06
- R07
Own read-only lookup, applicability, price provenance and approved catalog version selection. ADAPT pricing catalog/material reads. No mutation or live scraping. Depends on models and catalog_repository.

## `catalog_repository`
### Trace inputs
- M06
- R07
Own read-only SQLite access and typed projections. ADAPT storage connection/catalog/material readers. No draft or internal database access.

## `catalog_publication`
### Trace inputs
- M06
- R07
Offline reviewed allowlist import, validation, versioned catalog artifact. ADAPT seed/import mechanics; separate from public runtime. No upstream credentials or raw private data in public repo. Publication source workflow pending.

## `identity`
### Trace inputs
- M01
- R08
- R10
Own verified token context and pseudonymous owner mapping. NEW. Provider decision pending. No model-supplied owner authority.

## `draft_repository`
### Trace inputs
- M02
- M03
- M04
- R08
Own owner-scoped SQLite CRUD, atomic update, expiry checks, aggregate JSON persistence. ADAPT upstream estimate storage. No unscoped public operation; owner scope enforced in query and mutation. Concurrency policy pending.

## `estimate_service`
### Trace inputs
- M02–M05
- R01–R08
Own create/list/get/update/delete/calculate orchestration, quota and expiry policy, catalog binding and validation. ADAPT upstream estimate service; no Registry, billing or invoicing. Depends on models, calculation, catalog, draft_repository; receives verified owner context.

## `export_renderer`
### Trace inputs
- M05
- M07
- R09
Own PDF/XLSX rendering from authoritative calculation and public projection. ADAPT upstream exporter, which currently imports internal models. No independent totals or filesystem path exposed to caller. Inspect actual rendering and remove internal fields; verify displayed totals and uncertainty.

## `export_service`
### Trace inputs
- M07
- R08
- R09
Own authorized export creation/retrieval, bounded concurrency, expiry and artifact metadata. NEW/ADAPT. Depends on estimate_service, export_renderer and scoped artifact storage. No arbitrary path input.

## `quote_handoff`
### Trace inputs
- M08
- R09
Own prepared WhatsApp text and link from authorized estimate and centralized company contact config. NEW. No automatic sending, secrets or CRM.

## `maintenance`
### Trace inputs
- R08
- R10
Own scheduled expiry cleanup and resource maintenance. ADAPT upstream storage maintenance; explicit deletion and backup policy pending.

## `api`
### Trace inputs
- R08–R10
Own HTTP boundary, auth enforcement, bounded request schemas, error mapping and health. ADAPT upstream FastAPI routes by allowlist, not wholesale copy; no internal routes, static UI or kernel surface. Calls application services only.

## `mcp`
### Trace inputs
- R04
- R08–R10
Thin remote MCP adapter over official public HTTP API, preserves verified owner context. ADAPT upstream handwritten MCP. No direct storage, arithmetic or administrative tools. HTTPS Streamable HTTP; token forwarding/audience design pending.

## `runtime`
### Trace inputs
- R10
Own configuration, dependency wiring, rate/concurrency limits, deployment isolation and observability. ADAPT config/main; no internal service settings. Website integration remains separate static-site concern.

## Dependency constraints
models <- calculation; models <- repositories; catalog -> catalog_repository; estimate_service -> calculation/catalog/draft_repository; export_service -> estimate_service/export_renderer; quote_handoff -> estimate_service; API -> identity/application services; MCP -> public API. Runtime wires dependencies; maintenance uses scoped storage maintenance interfaces. No reverse dependency from core to transport. Exact ports and artifact storage ownership deferred to contracts.

## Evidence and gate
Inspected upstream estimate service, models, catalog storage, material service, connection, API imports/routes and exporter signatures. Exporter body, frontend runtime usage, full callable inventory and dependency graph remain unverified. Logical split is a proposal, not a claim of existing architecture. No code copied, no tests run, no deployment. Before closing State 3, resolve upstream coverage, review earlier states, exact module trace IDs and Workbench tooling gates.
