from __future__ import annotations

from re import compile

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher

class AshesRebornDeckSearcher(JSONDeckSearcher[Card]):

    ASHES_URL_PATTERN = compile(r'https:\/\/ashes.live\/decks\/share\/(.+)')
    ASHES_DB_URL_PATTERN = compile(r'https:\/\/ashesdb.plaidhatgames.com\/decks\/share\/(.+)')

    ASHES_API_TEMPLATE = 'https://api.ashes.live/v2/decks/shared/{deck_id}'
    ASHES_DB_API_TEMPLATE = 'https://apiasheslive.plaidhatgames.com/v2/decks/shared/{deck_id}'

    URL_PATTERNS = (ASHES_URL_PATTERN, ASHES_DB_URL_PATTERN)

    def request_for_match(self, match):
        template = self.ASHES_API_TEMPLATE if match.re is self.ASHES_URL_PATTERN else self.ASHES_DB_API_TEMPLATE
        return template.format(deck_id=match.group(1).strip().rstrip('/')), {}

    def iter_card_entries(self, data):
        if data.get('phoenixborn'):
            yield data['phoenixborn']
        yield from data.get('cards') or []
        yield from data.get('conjurations') or []

    async def parse_entry(self, entry, index):
        return Card.from_entry(id=entry.get('stub'), name=entry.get('name'),
                               quantity=1 if entry.get('count') is None else entry['count'],
                               index=index)
