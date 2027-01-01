from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, TypeVar

from plugins.abstraction_base.domain.Card import Card, InvalidCardEntry

T = TypeVar("T", bound="StarWarsUnlimitedCard")


@dataclass
class StarWarsUnlimitedCard(Card):
    title: Optional[str]


    @classmethod
    def from_card_data(cls: type[T], name: str, title: str | None, quantity: int | str, index: int) -> T:
        if not isinstance(name, str) or not name.strip():
            raise InvalidCardEntry("A Star Wars Unlimited card requires a name")
        title = title or ''
        return cls.from_entry(id=get_id_for_scm(name, title), name=name, title=title,
                              quantity=quantity, index=index)


def get_id_for_scm(name: str, title: str | None) -> str:
    return name if not title else f'{name}, {title}'
