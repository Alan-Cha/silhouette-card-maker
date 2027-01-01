from html import unescape
from json import loads
from re import compile, sub

from plugins.abstraction_base.application.DeckEntryParser import parse_entries
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.infrastructure.DeckSearcherAdapter import DeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, memoized_lookup
from plugins.lotr_lcg.domain.LotRCard import LotRCard
from plugins.lotr_lcg.infrastructure.RingsDBClient import BARE_ID_PATTERN, RINGSDB_BASE_URL, request_ringsdb

FELLOWSHIP_DECK_PATTERN = compile(r'Decks\[\d+\]\s*=\s*(\{.*?\});')
FELLOWSHIP_NAME_PATTERN = compile(r'<h1[^>]*>(.*?)</h1>')


async def load_card_catalog() -> dict[str, dict]:
    async def load():
        url = f'{RINGSDB_BASE_URL}/api/public/cards/'
        response = await request_ringsdb(url)
        return {card['code']: card for card in decode_json_response(response, url) if card.get('code')}
    return await memoized_lookup('ringsdb-card-catalog', load)


async def fetch_card_details(code: str) -> dict:
    async def load():
        url = f'{RINGSDB_BASE_URL}/api/public/card/{code}.json'
        return decode_json_response(await request_ringsdb(url), url)
    return await memoized_lookup(('ringsdb-card', code), load)


def build_image_url(image_path: str | None) -> str | None:
    if not image_path:
        return None
    if image_path.startswith(('http://', 'https://')):
        return image_path
    return f'{RINGSDB_BASE_URL}{image_path}'


def iter_deck_slots(deck: dict):
    heroes = deck.get('heroes') or {}
    slots = deck.get('slots') or {}
    for code in heroes:
        yield code, int(slots.get(code, heroes.get(code, 1)))
    for code, quantity in slots.items():
        if code not in heroes:
            yield code, int(quantity)


class RingsDBDeckSearcher(DeckSearcher[LotRCard]):
    URL_PATTERNS = (
        compile(r'https?://(?:www\.)?ringsdb\.com/decklist/view/(\d+)(?:/[^\s]*)?\s*$'),
        compile(r'https?://(?:www\.)?ringsdb\.com/api/public/decklist/(\d+)\.json\s*$'),
        BARE_ID_PATTERN,
    )
    match_mode = 'fullmatch'

    async def fetch_decks(self, identifier: str) -> list[dict]:
        url = f'{RINGSDB_BASE_URL}/api/public/decklist/{identifier}.json'
        deck = decode_json_response(await request_ringsdb(url), url)
        print(f'Deck: {deck.get("name", identifier)} (ID: {identifier})')
        return [deck]

    async def extract_deck_from_url(self, deck_url: str) -> Deck[LotRCard]:
        match = self.match_url(deck_url)
        if match is None:
            return Deck([])
        catalog = await load_card_catalog()
        decks = await self.fetch_decks(match.group(1))

        async def parse_slot(entry, index):
            code, quantity = entry
            card = catalog.get(code)
            if card is None:
                card = await fetch_card_details(code)
            return LotRCard.from_provider(card_code=code, name=card.get('name', code),
                                          image_url=build_image_url(card.get('imagesrc')),
                                          quantity=quantity, index=index)

        return await parse_entries((entry for deck in decks for entry in iter_deck_slots(deck)), parse_slot)


class RingsDBFellowshipDeckSearcher(RingsDBDeckSearcher):
    URL_PATTERNS = (
        compile(r'https?://(?:www\.)?ringsdb\.com/fellowship/view/(\d+)(?:/[^\s]*)?\s*$'),
        BARE_ID_PATTERN,
    )

    async def fetch_decks(self, identifier: str) -> list[dict]:
        html = (await request_ringsdb(f'{RINGSDB_BASE_URL}/fellowship/view/{identifier}')).text
        name_match = FELLOWSHIP_NAME_PATTERN.search(html)
        name = (unescape(sub(r'<[^>]+>', '', name_match.group(1))).strip()
                if name_match else f'Fellowship {identifier}')
        print(f'Fellowship: {name} (ID: {identifier})')
        decks = [loads(match.group(1)) for match in FELLOWSHIP_DECK_PATTERN.finditer(html)]
        for deck in decks:
            print(f'  Deck: {deck.get("name", "Unnamed Deck")}')
        return decks
