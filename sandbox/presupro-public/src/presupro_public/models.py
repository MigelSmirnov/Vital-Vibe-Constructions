from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class FixedLine:
    quantity: Decimal
    net_unit_price: Decimal | None


@dataclass(frozen=True)
class FixedDraft:
    revision: int
    zones: list[list[FixedLine]]
