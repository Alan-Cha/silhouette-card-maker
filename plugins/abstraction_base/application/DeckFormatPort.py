from __future__ import annotations

from abc import abstractmethod

from typing import ClassVar, Protocol
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class DeckFormatLike(Protocol[C]):
    """Parse text into a deck. Malformed documents raise; invalid entries may be skipped."""

    accepts_inline: ClassVar[bool]
    @abstractmethod
    async def parse_decklist(self, decklist: str) -> Deck[C]:
        ...
