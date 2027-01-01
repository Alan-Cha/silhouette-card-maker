from __future__ import annotations

from abc import abstractmethod

from typing import Protocol
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class DeckSearcherLike(Protocol[C]):
    """Remote deck retrieval. Unsupported/unavailable inputs may return an empty deck."""

    @abstractmethod
    async def is_url_for_deck(self, deck_url: str) -> bool:
        ...

    @abstractmethod
    async def extract_deck_from_url(self, deck_url: str) -> Deck[C]:
        ...
