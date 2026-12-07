"""Calculate the fixed-price projection of an authorized draft revision."""
from dataclasses import dataclass

from presupro_public.calculation import FixedLine, calculate_fixed_estimate


@dataclass(frozen=True)
class FixedDraft:
    revision: int
    zones: list[list[FixedLine]]


class RevisionConflict(Exception):
    pass


def calculate_revision(draft: FixedDraft, expected_revision: int | None) -> dict:
    if expected_revision is not None and draft.revision != expected_revision:
        raise RevisionConflict
    return {"revision": draft.revision, **calculate_fixed_estimate(draft.zones)}
