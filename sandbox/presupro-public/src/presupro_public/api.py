from typing import Annotated, Callable

from fastapi import APIRouter, Depends, HTTPException, Path
from pydantic import BaseModel, ConfigDict, Field

from presupro_public.estimate_service import FixedDraft, RevisionConflict, calculate_revision


class CalculationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    expected_revision: int | None = Field(default=None, ge=0, strict=True)


def calculation_router(verified_owner: Callable, load_active_draft: Callable[[str, str], FixedDraft | None]):
    """The loader returns one active fixed-price snapshot scoped to (owner, id)."""
    router = APIRouter()

    @router.post("/estimates/{estimate_id}/calculate")
    def calculate(estimate_id: Annotated[str, Path(pattern=r"^[A-Za-z0-9_-]{1,128}$")],
                  request: CalculationRequest, owner: str = Depends(verified_owner)) -> dict:
        if not owner:
            raise HTTPException(401, "Authentication required")
        draft = load_active_draft(owner, estimate_id)
        if draft is None:
            raise HTTPException(404, "Estimate not found")
        try:
            result = calculate_revision(draft, request.expected_revision)
        except RevisionConflict:
            raise HTTPException(409, "Estimate revision changed") from None
        # Encode currency amounts as exact decimal strings at the wire boundary.
        totals = result["known_totals"]
        return {**result, "known_totals": {key: str(value) for key, value in totals.items()}}

    return router
