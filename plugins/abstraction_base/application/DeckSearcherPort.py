from __future__ import annotations

from abc import abstractmethod

from typing import Protocol
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class DeckSearcherLike(Protocol[C]):
    """Remote deck retrieval.

    Extraction validates the reference itself and returns an empty deck for
    unsupported inputs. The separate async validation method remains useful
    for callers that need to distinguish invalid references from empty decks.
    Transport and provider-specific failures may propagate.
    """

    @abstractmethod
    async def is_url_for_deck(self, deck_url: str) -> bool:
        ...

    @abstractmethod
    async def extract_deck_from_url(self, deck_url: str) -> Deck[C]:
        ...
