from asyncio import to_thread
from collections.abc import Iterable
from re import IGNORECASE, Match, compile
from time import sleep

from plugins.abstraction_base.application.DeckEntryParser import parse_entries
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.infrastructure.DeckSearcherAdapter import DeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response
from plugins.keyforge.application.ArchonArcanaDeckFormat import parse_count
from plugins.keyforge.application.CardReference import is_reference_line
from plugins.keyforge.domain.KeyForgeCard import KeyForgeCard

DECK_API_TEMPLATE = 'https://www.keyforgegame.com/api/decks/{deck_id}/?links=cards'
UUID_PATTERN = compile(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', IGNORECASE)


def request_mastervault(deck_id: str) -> dict:
    # Preserve the original provider's transport dependency, but do not import
    # or initialize it for the local Archon Arcana format.
    import cloudscraper
    with cloudscraper.create_scraper() as scraper:
        url = DECK_API_TEMPLATE.format(deck_id=deck_id)
        response = scraper.get(url, headers={'accept': 'application/json'})
        response.raise_for_status()
        sleep(0.075)
        return decode_json_response(response, url)


def card_counts(data: dict) -> Iterable[tuple[str, int]]:
    cards_by_id = {card.get('id'): card for card in data.get('_linked', {}).get('cards', [])
                   if card.get('id') is not None}
    counts: dict[str, int] = {}
    for identifier in data.get('data', {}).get('_links', {}).get('cards', []):
        card = cards_by_id.get(identifier)
        if card is None:
            continue
        name = card.get('card_title_en') or card.get('card_title') or identifier
        counts[name] = counts.get(name, 0) + 1
    return counts.items()


class MasterVaultDeckSearcher(DeckSearcher[KeyForgeCard]):
    URL_PATTERNS = (UUID_PATTERN,)
    match_mode = 'search'

    def match_url(self, deck_url: str) -> Match[str] | None:
        if not is_reference_line(deck_url):
            return None
        match = super().match_url(deck_url)
        if match is None:
            print(f'Error: could not find a deck ID in "{deck_url}"')
        return match

    async def extract_deck_from_url(self, deck_url: str) -> Deck[KeyForgeCard]:
        match = self.match_url(deck_url)
        if match is None:
            return Deck([])
        # A failed deck should not prevent subsequent references from loading.
        try:
            data = await to_thread(request_mastervault, match.group(0))
            return await parse_entries(card_counts(data), parse_count)
        except Exception as error:
            print(f'Error: {deck_url}: {error}')
            return Deck([])
