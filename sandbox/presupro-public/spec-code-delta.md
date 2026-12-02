# Calculation reconciliation — Discovery

Owner decision: one authoritative Python backend calculation engine. No JavaScript engine or UI port. Frontend is evidence for discovery only.

Observed differences in pinned upstream source (not runtime-tested):

| Area | Backend | Frontend | Action |
|---|---|---|---|
| Rounding | Intermediate rounding | No explicit intermediate rounding | Preserve backend; parity fixtures |
| Discount and markup | Discount before markup | Markup before discount | Preserve backend baseline; compare component totals and rounding |
| Missing price | May resolve to zero | Skips unpriced rows; flags some | Specify explicit incomplete estimate state for all unpriced rows |
| Catalog fallback | Preferred priced product | Display helper can fall back to first priced product | Review tax basis and price provenance; no silent substitution |

Whether frontend computation is used in live mode remains unverified. Do not infer a production defect from static comparison alone. Embedded demonstration data must not be copied. Full spec/code callable reconciliation remains open. No original code modified, no tests run, no deployment.
