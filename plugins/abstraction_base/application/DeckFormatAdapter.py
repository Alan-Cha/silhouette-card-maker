from __future__ import annotations

from abc import abstractmethod
from collections.abc import Iterable
from typing import Any

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.application.DeckEntryParser import parse_entries
from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike


class DeckFormat(DeckFormatLike[C]):
    accepts_inline = False
    default_decklist_delimiter = '\n'

    def __init__(self, decklist_delimiter: str | None = None):
        self.deck_splitter_delimiter = (self.default_decklist_delimiter
                                        if decklist_delimiter is None else decklist_delimiter)

    def iter_card_entries(self, decklist: str) -> Iterable[Any]:
        return decklist.strip().split(self.deck_splitter_delimiter)

    @abstractmethod
    async def parse_entry(self, entry: Any, index: int) -> C | None:
        """Return one card, or None to skip the entry."""
        raise NotImplementedError

    async def parse_decklist(self, decklist: str) -> Deck[C]:
        return await parse_entries(self.iter_card_entries(decklist), self.parse_entry)
