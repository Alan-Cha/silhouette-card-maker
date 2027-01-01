from __future__ import annotations

from re import compile

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher

class CookieRunDeckSearcher(JSONDeckSearcher[Card]):

    URL_PATTERNS = (compile(r'https:\/\/play\.cookieruntcg\.com\/decks\/(.+)'),)
    API_TEMPLATE = 'https://play-api.carde.io/v1/decks/{deck_id}'

    def iter_card_entries(self, payload):
        data = payload.get('data') or {}
        sections = (data.get('deck') or {}).get('sections') or []
        if not sections:
            return
        details = {card.get('_id'): card for card in data.get('cards') or []}
        for row in sections[0].get('cards') or []:
            if row.get('cardId') in details:
                yield row, details[row['cardId']]

    async def parse_entry(self, entry, index):
        row, details = entry
        return Card.from_entry(id=details.get('slug'), name=details.get('name'),
                               quantity=row.get('count'), index=index)
