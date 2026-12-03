# PresuPro engineering skills — pilot

Apply these repository-local instructions alongside root AGENTS.md and the approved Architecture Control Proposal. No external skill installation is implied.

## Architecture impact review
Read SPEC, affected rule IDs, module responsibilities, manifest and migration inventory. Identify affected owners, imports, public operations and tests before editing. Obtain owner approval before changing business rules, API, schema, auth, dependencies or boundaries.

## Implementation and verification
Keep changes within the existing branch and sandbox. Use typed contracts, deterministic AST indexing and explicit dependency edges. Add positive and negative regression tests. Never weaken a gate to pass. Treat dynamic imports and registrations as unresolved until reviewed and runtime-tested.

## Migration and security
Keep private callable evidence outside the public repository. Record public-safe dispositions and target coverage. Do not claim parity or owner isolation from static analysis. Require runtime discovery, cross-owner tests, price parity and deployment isolation before release.

## Evidence and handoff
Run the pilot tests and repository checks. Record actual outcomes, commit IDs, missing evidence and next steps in HANDOFF and session-state. No deployment, no main changes. A synthetic fixture pass is not application acceptance.
