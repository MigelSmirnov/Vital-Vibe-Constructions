from dataclasses import dataclass
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


@dataclass(frozen=True)
class FixedLine:
    quantity: Decimal
    net_unit_price: Decimal | None
    kind: str | None = None
    name: str | None = None
    unit: str | None = None
    price_source: str | None = None


@dataclass(frozen=True)
class FixedDraft:
    revision: int
    zones: list[list[FixedLine]]

Amount = Annotated[Decimal, Field(ge=0, max_digits=12, decimal_places=4)]


class DraftItemInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    kind: Literal["material", "labor"]
    name: Annotated[str, Field(min_length=1, max_length=120)]
    unit: Annotated[str, Field(min_length=1, max_length=20)]
    quantity: Amount
    user_net_unit_price_eur: Amount | None = Field(
        default=None, description="User-provided material price excluding VAT, in EUR per stated unit."
    )

    @model_validator(mode="after")
    def check_labor_rate(self):
        if self.kind == "labor" and self.user_net_unit_price_eur is not None:
            raise ValueError("Company labor prices must come from the approved catalog")
        return self

    def snapshot(self) -> FixedLine:
        price = self.user_net_unit_price_eur
        return FixedLine(self.quantity, price, self.kind, self.name, self.unit,
                         "user_provided" if price is not None else "unknown")


ZoneItems = Annotated[list[DraftItemInput], Field(min_length=1, max_length=50)]
DraftZones = Annotated[list[ZoneItems], Field(min_length=1, max_length=20)]


class DraftQuotaExceeded(Exception):
    pass


class RequestConflict(Exception):
    pass
