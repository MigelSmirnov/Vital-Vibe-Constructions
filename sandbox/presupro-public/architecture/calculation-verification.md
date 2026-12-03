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
