# Calculation verification plan

Status: discovery evidence and proposed synthetic acceptance cases; not implementation approval or runtime parity evidence.

Authority: R04, R05, R11, R12, R13 and M04/M05. Keep the existing approved policy. No upstream source, internal pricing inputs, customer data or private revision identifiers in this document.

## Synthetic public-price cases

Use invented public selling prices and quantities. These are test inputs, not catalog rates or company quotes.

| Case | Inputs | Expected |
|---|---|---|
| P01 | 2 units, 10% waste, net selling price EUR 10, standard IVA 21% | quantity 2.2, net 22.00, IVA 4.62, gross 26.62 |
| P02 | 3 units, 12.5% waste, net selling price EUR 7.77, standard IVA 21% | quantity 3.375, net 26.22, IVA 5.51, gross 31.73 |
| P03 | Explicit zero price versus absent price | distinguish known zero from unresolved |
| P04 | Gross user material price | do not add IVA a second time |
| P05 | Unknown tax basis | explicit uncertainty, no invented net/gross conversion |
| P06 | Company labor rate override by caller | reject at authoritative boundary |
| P07 | Approved range or lower bound | preserve uncertainty, no invented midpoint or upper bound |
| P08 | Unapproved discount on company labor | reject at authoritative boundary |

P01/P02 are independent public arithmetic examples, not claims of upstream parity. Exact equivalent-selling-price parity fixtures must be evaluated against the pinned private baseline, including intermediate rounding and approved discounts. Reduced IVA remains an internal calculation capability, not a public caller choice.

## Gates

- Complete private callable inventory and review exclusions before extraction.
- Resolve exact normalization, rounding, range aggregation, tax basis and discount contracts before implementing public signatures.
- Keep calculation independent of persistence, network and identity.
- Add behavior tests and map R04/R05/R13 only after actual execution.
- Keep public model and operation contracts provisional until approved.

No application source added; no product tests executed; no deployment.

## Discovery follow-up — 2026-12-04

Static review confirms that legacy backend and browser calculations are not interchangeable. The public Python calculation must be authoritative; browser previews and export summaries must not introduce independent monetary results. Preserve approved public selling-price policy rather than reproducing internal pricing inputs.

Additional proposed synthetic checks (not executed):

| Case | Contract to verify |
|---|---|
| P09 | Fractional quantity and waste: compare intermediate quantity normalization and cent rounding with the private reference using equivalent public selling prices. |
| P10 | Multiple lines and sections: totals and tax breakdown reconcile with the authoritative line results, including cent-rounding boundaries. |
| P11 | Missing labor or material price: unresolved status is preserved consistently in calculation, API and export. |
| P12 | PDF/XLSX section and grand totals agree with the authoritative calculation, including waste and approved adjustments. |
| P13 | Reject non-finite numeric inputs and invalid negative quantities at the authoritative boundary. |
| P14 | Updating a draft preserves identity and distinguishes omitted fields from explicit empty collections; no implicit repricing. |

These are proposed acceptance checks, not approved signatures or a rounding-policy change. Detailed upstream callable evidence must remain private. Inventory remains incomplete; no parity or runtime gate passed in this session.

## P03, P11 and P12 — one draft before and after pricing

Use one material at EUR 100 net and one hour of labor. Both quantities are one, IVA is 21%, and waste and adjustments are zero. The labor rates below are synthetic approved fixture values. P06 still applies to caller overrides.

| Labor price | Expected estimate | Expected labor row in the calculation and PDF/XLSX |
|---|---|---|
| Absent | Incomplete, one unresolved line. Known net EUR 100.00, IVA EUR 21.00, known gross EUR 121.00. | Unit price and line amount marked as unknown. |
| EUR 50 net | Complete. Net EUR 150.00, IVA EUR 31.50, gross EUR 181.50. | Unit price and net line amount EUR 50.00. |
| Explicit EUR 0 | Complete. Net EUR 100.00, IVA EUR 21.00, gross EUR 121.00. | Numeric zero for both price and amount. |

Recalculate and regenerate both exports after each change. Check completeness and the labor row as well as the gross amount. The absent and zero cases have the same numeric gross for known lines. Any client displaying the calculation should preserve the server's completeness result. These are acceptance expectations for the public implementation.
