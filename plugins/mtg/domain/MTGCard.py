from __future__ import annotations
from dataclasses import dataclass
from typing import TypeVar

from plugins.abstraction_base.domain.Card import Card, InvalidCardEntry
from plugins.abstraction_base.domain.CardIdentity import card_id

T = TypeVar("T", bound="MTGCard")


@dataclass
class MTGCard(Card):
    set_code: str = ''
    collector_number: str = ''
    front_url: str = ''
    back_url: str = ''
    is_token: bool = False

    @classmethod
    def from_card_data(cls: type[T], name: str, quantity: int | str, index: int,
                       set_code: str = '', collector_number: str = '',
                       front_url: str = '', back_url: str = '', is_token: bool = False) -> T:
        name = str(name or '').strip()
        if not name:
            raise InvalidCardEntry('A card requires a name')
        set_code = str(set_code or '').strip().lower()
        collector_number = str(collector_number or '').strip()
        front_url = str(front_url or '').strip()
        back_url = str(back_url or '').strip()
        label = f'{name}_token' if is_token else name
        return cls.from_entry(
            id=card_id(label, 'scryfall', name, set_code, collector_number, front_url, back_url, is_token),
            name=name,
            quantity=quantity,
            index=index,
            set_code=set_code,
            collector_number=collector_number,
            front_url=front_url,
            back_url=back_url,
            is_token=is_token,
        )
