from __future__ import annotations

from re import compile
from json import dumps

from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_WEB_HEADERS

class SorceryDeckSearcher(JSONDeckSearcher[SorceryCard]):

    URL_PATTERNS = (compile(r'https:\/\/sorcerytcg.com\/decks\/(.+)'),)
    API_URL = 'https://sorcerytcg.com/api/trpc/'
    DECK_ENDPOINT = 'deck.get'
    SORCERY_REFERER = 'https://sorcerytcg.com/'

    def request_for_match(self, match):
        deck_id = match.group(1).strip()
        url = self.API_URL + self.DECK_ENDPOINT
        payload = {'0': {'json': {'id': deck_id}}}
        return url, dict(headers=dict(DEFAULT_WEB_HEADERS, referer=self.SORCERY_REFERER),
                         params={'batch': '1', 'input': dumps(payload)})

    def iter_card_entries(self, data):
        cards = data[0].get('result', {}).get('data', {}).get('json', {}).get('decklist', []) or []
        if isinstance(cards, dict):
            yield cards
        else:
            yield from cards

    async def parse_entry(self, entry, index):
        card = entry.get('card', {})
        name = card.get('name')
        if not isinstance(name, str) or not name.strip():
            return None
        printing = entry.get('printingId')
        printings = card.get('printings', [])
        selected = next((target for target in printings if target.get('id') == printing),
                        printings[0] if printings else {})
        url = selected.get('meta', {}).get('image')
        return SorceryCard.from_card_data(name, entry.get('quantity'), index, selected.get('id'), url)
