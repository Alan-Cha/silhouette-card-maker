from __future__ import annotations

from re import compile

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher

class CyberpunkDeckSearcher(JSONDeckSearcher[Card]):

    URL_PATTERN = compile(r'https:\/\/cyberpunktcg.com\/decks\/(.+)')
    API_TEMPLATE = 'https://api.netdeck.gg/api/cyberpunk/decks/{deck_id}'

    def iter_card_entries(self, data):
        for zone in data.get('zones') or []:
            yield from zone.get('cards') or []

    async def parse_entry(self, entry, index):
        card = entry.get('card') or {}
        return Card.from_entry(id=card.get('printing_id'), name=card.get('slug'),
                               quantity=entry.get('quantity'), index=index)
