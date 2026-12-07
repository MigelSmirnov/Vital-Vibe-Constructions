"""Fixed EUR net prices resolved by the server, with standard 21% IVA."""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP


@dataclass(frozen=True)
class FixedLine:
    quantity: Decimal
    net_unit_price: Decimal | None


def calculate_fixed_estimate(zones: list[list[FixedLine]]) -> dict:
    """Calculate one revision, preserving the input order for line references."""
    cent = Decimal("0.01")
    net = iva = Decimal("0.00")
    unpriced = []
    for zone_index, zone in enumerate(zones):
        for item_index, line in enumerate(zone):
            if not line.quantity.is_finite() or line.quantity < 0:
                raise ValueError("Quantity must be finite and nonnegative")
            price = line.net_unit_price
            if price is None:
                unpriced.append({
                    "zone_index": zone_index,
                    "item_index": item_index,
                    "reason": "missing_price",
                })
                continue
            if not price.is_finite() or price < 0:
                raise ValueError("Price must be finite and nonnegative")
            line_net = (line.quantity * price).quantize(cent, rounding=ROUND_HALF_UP)
            net += line_net
            iva += (line_net * Decimal("0.21")).quantize(cent, rounding=ROUND_HALF_UP)
    return {
        "known_totals": {"currency": "EUR", "net": net, "iva": iva, "gross": net + iva},
        "complete": not unpriced,
        "unpriced_items": unpriced,
    }
