from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.application.DeckSearcherPort import DeckSearcherLike
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class URLDeckFormat(DeckFormatLike[C]):
    """Load one or more remote decks using an injected searcher."""
    accepts_inline = True
    allow_multiple_urls = True

    def __init__(self, deck_searcher: DeckSearcherLike[C], decklist_delimiter: str = '\n'):
        if not all(callable(getattr(deck_searcher, m, None)) for m in ("is_url_for_deck", "extract_deck_from_url")):
            raise TypeError("URL deck formats require a deck searcher")
        self.deck_splitter_delimiter = decklist_delimiter
        self.deck_searcher = deck_searcher

    async def parse_decklist(self, decklist: str) -> Deck[C]:
        cards: list[C] = []
        offset = 0
        urls = (decklist.strip().split(self.deck_splitter_delimiter)
                if self.allow_multiple_urls else [decklist.strip()])
        for url in urls:
            url = url.strip()
            if not await self.deck_searcher.is_url_for_deck(url):
                if not self.allow_multiple_urls:
                    print(f'Invalid deck URL: {url}')
                continue
            deck = await self.deck_searcher.extract_deck_from_url(url)
            # Imported decks number their entries independently. Rebase later
            # decks so different physical entries cannot collide on output.
            for card in deck.cards:
                card.placements = [index + offset for index in card.placements]
            cards.extend(deck.cards)
            offset = max((index for card in deck.cards for index in card.placements), default=offset)
        return Deck(cards=cards)
