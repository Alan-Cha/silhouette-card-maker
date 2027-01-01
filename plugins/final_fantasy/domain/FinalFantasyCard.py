from __future__ import annotations

from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card, InvalidCardEntry
from plugins.abstraction_base.domain.CardIdentity import card_id


@dataclass
class FinalFantasyCard(Card):
    category: str | None = None
    serial_code: str | None = None

    @classmethod
    def from_card_data(cls, *, name: str, quantity: int | str, index: int,
                       category: str | None = None, serial_code: str | None = None) -> FinalFantasyCard:
        if serial_code is None and not name.strip():
            raise InvalidCardEntry('A card requires an identifier')
        identifier = serial_code if serial_code is not None else card_id(name, 'fftcg', name, category)
        return cls.from_entry(id=identifier, name=name, quantity=quantity, index=index,
                              category=category, serial_code=serial_code)
