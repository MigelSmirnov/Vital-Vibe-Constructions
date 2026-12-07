"""Calculate the fixed-price projection of an authorized draft revision."""
from presupro_public.models import FixedDraft

from presupro_public.calculation import calculate_fixed_estimate


class RevisionConflict(Exception):
    pass


def calculate_revision(draft: FixedDraft, expected_revision: int | None) -> dict:
    if expected_revision is not None and draft.revision != expected_revision:
        raise RevisionConflict
    return {"revision": draft.revision, **calculate_fixed_estimate(draft.zones)}
