from abc import abstractmethod
from re import Match
from typing import Any
from collections.abc import Iterable

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.application.DeckEntryParser import parse_entries
from plugins.abstraction_base.infrastructure.DeckSearcherAdapter import DeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request


class JSONDeckSearcher(DeckSearcher[C]):
    """Shared request and entry pipeline; providers supply their payload schema."""

    API_TEMPLATE = ''

    def __init__(self):
        super().__init__()
        if type(self).request_for_match is JSONDeckSearcher.request_for_match and '{deck_id}' not in self.API_TEMPLATE:
            raise ValueError(f'{type(self).__name__}: configure API_TEMPLATE or request_for_match')

    def request_for_match(self, match: Match[str]) -> tuple[str, dict[str, Any]]:
        return self.API_TEMPLATE.format(deck_id=match.group(1).strip()), {}

    @abstractmethod
    def iter_card_entries(self, data: Any) -> Iterable[Any]:
        ...

    @abstractmethod
    async def parse_entry(self, entry: Any, index: int) -> C | None:
        ...

    async def extract_deck_from_url(self, deck_url: str) -> Deck[C]:
        match = self.match_url(deck_url)
        if match is None:
            return Deck(cards=[])
        url, options = self.request_for_match(match)
        response = await perform_web_request(url, **options)
        if response is None:
            return Deck(cards=[])
        return await parse_entries(self.iter_card_entries(decode_json_response(response, url)), self.parse_entry)
