import uuid
from collections.abc import Mapping


class CardValuesError(ValueError):
    """A card's values were refused. Its text is the detail the card routes answer, word for word;
    `index` is the card's place from 0 among those sent, 0 for a card sent alone."""

    index: int

    def __init__(self, message: str, index: int = 0) -> None:
        super().__init__(message)
        self.index = index


def is_blank(value: str) -> bool:
    return value.strip() == ""


def reject_unknown_fields(
    values: Mapping[uuid.UUID, str], field_ids: set[uuid.UUID], index: int = 0
) -> None:
    """Raises CardValuesError, with the detail naming the unknown ids, when `values` names a field
    that is not among `field_ids`."""
    unknown = values.keys() - field_ids
    if unknown:
        raise CardValuesError(
            f"values references field id(s) not active on this deck: "
            f"{sorted(str(f) for f in unknown)}",
            index,
        )
