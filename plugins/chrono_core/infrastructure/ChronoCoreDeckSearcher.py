from __future__ import annotations

from re import compile

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher

class ChronoCoreDeckSearcher(JSONDeckSearcher[Card]):

    URL_PATTERNS = (compile(r'https:\/\/sleeved.gg\/chrono-core\/decks\/(.+)'),)
    API_TEMPLATE = 'https://api.sleeved.gg/decks/{deck_id}'

    def iter_card_entries(self, data):
        return data.get('cards') or []

    async def parse_entry(self, entry, index):
        return Card.from_entry(id=entry.get('id'), name=entry.get('displayLabel'),
                               quantity=entry.get('quantity'), index=index)
