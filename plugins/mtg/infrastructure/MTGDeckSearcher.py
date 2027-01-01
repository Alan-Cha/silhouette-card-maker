from asyncio import to_thread
from re import compile, IGNORECASE

from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.infrastructure.DeckSearcherAdapter import DeckSearcher
from plugins.mtg.domain.MTGCard import MTGCard


class MTGDeckSearcher(DeckSearcher[MTGCard]):
    URL_PATTERNS = (compile(r'^https?://[^\s]+$', flags=IGNORECASE),)

    match_mode = 'fullmatch'

    def _extract_deck(self, deck_url):
        # Keep the existing multi-site scraper (including its lazy generators)
        # off the asyncio event loop; these dependencies are only needed for URL import.
        import cloudscraper
        import mtg_parser

        cards = []
        with cloudscraper.create_scraper() as scraper:
            try:
                parsed = mtg_parser.parse_deck(deck_url, scraper)
                if parsed is None:
                    print(f'URL not recognized by any supported site: {deck_url}')
                    return Deck(cards=[])
                for index, card in enumerate(parsed, start=1):
                    try:
                        cards.append(MTGCard.from_card_data(
                            card.name, card.quantity, index, card.extension, card.number,
                        ))
                    except (ValueError, TypeError, AttributeError) as error:
                        print(f'Warning: invalid URL card at {index}: {error}')
            except Exception as error:
                # Preserve cards already yielded if a lazy site parser fails.
                print(f'Failed to parse deck from URL: {deck_url} ({error!r})')
        return Deck(cards=cards)

    async def extract_deck_from_url(self, deck_url: str) -> Deck[MTGCard]:
        if self.match_url(deck_url) is None:
            return Deck(cards=[])
        return await to_thread(self._extract_deck, deck_url)
