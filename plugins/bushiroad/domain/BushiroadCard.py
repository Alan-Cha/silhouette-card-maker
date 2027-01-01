from __future__ import annotations

from dataclasses import dataclass
from typing import TypeVar
from plugins.abstraction_base.domain.CardIdentity import card_id
from typing import Optional

from plugins.abstraction_base.domain.Card import Card
from plugins.bushiroad.domain.BushiroadGame import BushiroadGameTitle

T = TypeVar("T", bound="BushiroadCard")


@dataclass
class BushiroadCard(Card):
    bushiroad_game: BushiroadGameTitle
    front_image_url: str
    back_image_url: Optional[str]

    @classmethod
    def from_card_data(cls: type[T], name: str, quantity: int | str, index: int,
                       game: BushiroadGameTitle, front_url: str, back_url: str | None) -> T:
        return cls.from_entry(id=card_id(name, 'bushiroad', game.value, name, front_url, back_url),
                              name=name, quantity=quantity, index=index, bushiroad_game=game,
                              front_image_url=front_url, back_image_url=back_url)
