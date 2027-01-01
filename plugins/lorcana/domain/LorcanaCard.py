from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar
from plugins.abstraction_base.domain.CardIdentity import card_id

from plugins.abstraction_base.domain.Card import Card

T = TypeVar("T", bound="LorcanaCard")


@dataclass
class LorcanaCard(Card):
    enchanted: bool

    @classmethod
    def from_card_data(cls: type[T], name: str, quantity: int | str, index: int, enchanted: bool = False) -> T:
        return cls.from_entry(id=card_id(name, 'lorcana', name, enchanted), name=name,
                              quantity=quantity, index=index, enchanted=enchanted)
