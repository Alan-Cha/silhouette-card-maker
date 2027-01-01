from __future__ import annotations
from dataclasses import dataclass
from typing import TypeVar

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardIdentity import card_id

T = TypeVar("T", bound="MPCFillCard")


@dataclass
class MPCFillCard(Card):
    front_id: str = ''
    back_id: str = ''
    back_name: str = ''

    @classmethod
    def from_slot(cls: type[T], index: int, front_id: str, name: str,
                  back_id: str = '', back_name: str = '') -> T:
        # Both faces identify a physical card. Identical fronts paired with
        # different backs must never be deduplicated as a single card.
        return cls.from_entry(
            id=card_id(name, 'mpcfill', front_id, back_id),
            name=name,
            quantity=1,
            index=index,
            front_id=front_id,
            back_id=back_id,
            back_name=back_name,
        )

    def artwork_id(self, face: CardFace) -> str:
        return self.front_id if face == CardFace.FRONT else self.back_id
