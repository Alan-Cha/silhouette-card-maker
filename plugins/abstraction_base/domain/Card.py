from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, TypeVar

from plugins.abstraction_base.domain.CardImage import CardImage


class InvalidCardEntry(ValueError):
    """A deck entry has no usable identity or positive integral quantity."""


@dataclass
class Card:
    id: str | int
    name: str | int | None
    placements: list[int]
    front_image: CardImage | None = field(default=None, kw_only=True)
    back_image: CardImage | None = field(default=None, kw_only=True)

    @property
    def quantity(self) -> int:
        return len(self.placements)

    @classmethod
    def from_entry(cls: type[C], *, id: str | int, name: str | int | None,
                   quantity: int | str, index: int, **kwargs: Any) -> C:
        if not isinstance(id, (str, int)) or isinstance(id, bool) or not str(id).strip():
            raise InvalidCardEntry('A card requires an identifier')
        try:
            count = int(quantity)
        except (TypeError, ValueError, OverflowError) as error:
            raise InvalidCardEntry('A card requires a positive integral quantity') from error
        if isinstance(quantity, bool) or count <= 0 or (not isinstance(quantity, str) and count != quantity):
            raise InvalidCardEntry('A card requires a positive integral quantity')
        return cls(
            id=id, name=name,
            placements=[index] * count,
            **kwargs,
        )


C = TypeVar('C', bound=Card)
