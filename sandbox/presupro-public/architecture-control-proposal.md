# Architecture Control — PresuPro Public pilot
Status: proposal for owner review. No installation, implementation, or formal Workbench waiver yet.

## Goal
Prevent architecture drift and lost migration functionality without requiring full specification-to-code generation. Existing product documents remain authoritative for business decisions; code owns concrete signatures and types.

## Evidence
- dobryakov/cursor-rules (master): architecture, dependency, testing and documentation rules inspected. Adapt contract impact review, dependency tests, regression tests and documentation sync; do not blindly import Docker-only or frontend proxy assumptions.
- dobryakov/git-evolution-audit: README inspected; deterministic churn/co-change metrics and evidence-linked interpretation. Optional retrospective audit, not a dependency gate. Source execution/security/license review before adoption.
- tshemsedinov/reslop: README inspected; optional review/repair workflow. Architecture course supports separation of intent, constraints, code and tests. Exact executable architecture DSL implementation not verified; Guru catalog unavailable.
- Existing Workbench design_index, design_trace and design_lint inspected: explicit structural indexing, primary ownership and security review principles reusable; no full pipeline required if owner approves alternative.

## Minimal pilot
1. AGENTS.md: read architecture and affected rule IDs before editing; plan, implement, test, report. No autonomous changes to public API, schema, auth, dependencies, pricing rules or architectural boundaries without approved decision.
2. architecture/architecture.json: stable module IDs, path scopes, allowed internal dependency edges, rule ownership and public operations. One primary owner per rule or explicit cross-cutting disposition. Explicit external dependency allowlist.
3. architecture/migration_map.json: public-safe dispositions and target coverage; private upstream callable-level evidence stays private. Every source callable accounted for before migration gate.
4. tools/build_index.py: deterministic Python AST inventory of modules, symbols, signatures, static imports, declared route/tool registrations and test IDs; unresolved dynamic imports/registrations reported, not inferred. Generated JSON and Mermaid views are derived artifacts, not normative sources.
5. tools/check_architecture.py: validate manifest, unknown modules, forbidden edges, cycles, public surface drift, explicit rule-to-test links and migration dispositions. CI regenerates index and checks; tests prove behavior, not merely links. Runtime route/MCP discovery tests supplement static analysis.
6. CI: required architecture, parity, security and integration checks; protect policy files and workflow changes with human review. No agent may weaken gates to pass. Static analysis is not proof of isolation; deployment network/secret/database isolation and cross-owner tests required.

## Workflow
Task -> inspect graph and rules -> identify impact -> approval if boundary changes -> implement -> regenerate graph -> run checks -> review diff -> commit. Optional periodic git evolution audit. No graph database, hosted agent, new DSL interpreter, or universal platform in MVP. JSON chosen to avoid extra parser dependency; reconsider only if useful.

## Acceptance
Synthetic forbidden calculation-to-storage import fails; unregistered module/tool fails; missing migration disposition fails; intentional approved changes pass; generated index deterministic; owner isolation and price parity tests pass. No private source or sensitive data in public repo. Pilot before generalization.

## Open
Owner approval of lightweight process, private upstream evidence location, exact CI integration and source inventory. No tests run; no tools installed; no production changes. Existing website handoff/session-state updates remain pending.

## Owner decision
Approved: PresuPro Public is the first Architecture Control pilot. Full Workbench/Factory admission is not mandatory for this pilot; retain existing product decisions, discovery, explicit migration coverage, security review, parity and CI gates. Concrete contracts live in typed code and tests. Do not generalize to other projects before pilot evidence. Implementation remains pending; no gate is considered passed merely by this approval.

## Owner-approved PanelForge reference
Reuse the principles of the existing PanelForge frontend contract checker, inspected in code-factory main. It fails on invalid YAML, missing/unowned source paths, documented TypeScript field-name drift and locale-key mismatch; source changes without YAML changes produce a warning, not failure. Adapt to Python: manifest validity, unique file ownership, explicit path existence, public model/operation surface comparison, allowed imports and cycles, regenerated index freshness. Git diff without policy changes is advisory unless actual contract drift is detected. Do not require meaningless manifest edits for implementation-only changes. Dynamic registrations/imports require review and runtime tests. No private source copied. Checker implementation and tests remain next-session work, per agreed session scope.
