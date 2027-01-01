from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar
from plugins.abstraction_base.domain.CardIdentity import card_id

from plugins.abstraction_base.domain.Card import Card

T = TypeVar("T", bound="SorceryCard")


@dataclass
class SorceryCard(Card):
    variant_image_url: str | None

    @classmethod
    def from_card_data(cls: type[T], name: str, quantity: int | str, index: int,
                       variant_id: str | int | None, variant_image_url: str | None) -> T:
        return cls.from_entry(id=card_id(name, 'sorcery', name, variant_id, variant_image_url),
                              name=name, quantity=quantity, index=index,
                              variant_image_url=variant_image_url)
