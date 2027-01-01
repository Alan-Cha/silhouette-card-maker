from __future__ import annotations

from re import compile
from json import dumps

from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_WEB_HEADERS

class CuriosaDeckSearcher(JSONDeckSearcher[SorceryCard]):

    URL_PATTERN = compile(r'https:\/\/curiosa.io\/decks\/(.+)')
    API_URL = 'https://curiosa.io/api/trpc/'
    DECK_ENDPOINTS = [
        'deck.getDecklistById',
        'deck.getAvatarById',
        'deck.getSideboardById',
        'deck.getMaybeboardById',
    ]
    CURIOSA_REFERER = 'https://curiosa.io/'

    def request_for_match(self, match):
        deck_id = match.group(1).strip()
        url = self.API_URL + ','.join(self.DECK_ENDPOINTS)
        payload = {str(i): {'json': {'id': deck_id}} for i in range(len(self.DECK_ENDPOINTS))}
        return url, dict(headers=dict(DEFAULT_WEB_HEADERS, referer=self.CURIOSA_REFERER),
                         params={'batch': '1', 'input': dumps(payload)})

    def iter_card_entries(self, data):
        for result in data:
            cards = result.get('result', {}).get('data', {}).get('json') or []
            if isinstance(cards, dict):
                yield cards
            else:
                yield from cards

    async def parse_entry(self, entry, index):
        card = entry.get('card') or {}
        name = card.get('name')
        if not isinstance(name, str) or not name.strip():
            return None
        variants = card.get('variants') or []
        selected = next((v for v in variants if v.get('id') == entry.get('variantId')),
                        variants[0] if variants else {})
        url = selected.get('src')
        return SorceryCard.from_card_data(name, entry.get('quantity'), index, selected.get('id'), url)
