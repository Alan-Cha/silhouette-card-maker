from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar
from plugins.abstraction_base.domain.CardIdentity import card_id

from plugins.abstraction_base.domain.Card import Card
from plugins.flesh_and_blood.domain.Pitch import Pitch

T = TypeVar("T", bound="FleshAndBloodCard")


@dataclass
class FleshAndBloodCard(Card):
    pitch: Pitch

    @classmethod
    def from_card_data(cls: type[T], name: str, quantity: int | str, index: int, pitch: Pitch) -> T:
        return cls.from_entry(id=get_card_id(name, pitch),
                              name=name, quantity=quantity, index=index, pitch=pitch)


def get_card_id(name: str, pitch: Pitch) -> str:
    return card_id(name, 'flesh_and_blood', name, pitch.value)
