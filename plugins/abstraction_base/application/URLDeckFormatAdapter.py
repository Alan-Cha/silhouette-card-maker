from dataclasses import replace

from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.application.DeckSearcherPort import DeckSearcherLike
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class URLDeckFormat(DeckFormatLike[C]):
    """Load one or more remote decks using an injected searcher."""
    accepts_inline = True

    def __init__(self, deck_searcher: DeckSearcherLike[C], decklist_delimiter: str = '\n', *,
                 allow_multiple_urls: bool = True):
        if not all(callable(getattr(deck_searcher, m, None)) for m in ("is_url_for_deck", "extract_deck_from_url")):
            raise TypeError("URL deck formats require a deck searcher")
        self.deck_splitter_delimiter = decklist_delimiter
        self.deck_searcher = deck_searcher
        self.allow_multiple_urls = allow_multiple_urls

    async def parse_decklist(self, decklist: str) -> Deck[C]:
        cards: list[C] = []
        offset = 0
        urls = (decklist.strip().split(self.deck_splitter_delimiter)
                if self.allow_multiple_urls else [decklist.strip()])
        for url in urls:
            url = url.strip()
            # Multi-reference extraction already guards unsupported input.
            # Single-reference formats keep their distinct invalid-URL notice.
            if not self.allow_multiple_urls and not await self.deck_searcher.is_url_for_deck(url):
                print(f'Invalid deck URL: {url}')
                continue
            deck = await self.deck_searcher.extract_deck_from_url(url)
            # Imported decks number their entries independently. Rebase later
            # decks so different physical entries cannot collide on output.
            rebased = [replace(card, placements=[index + offset for index in card.placements])
                       for card in deck.cards]
            cards.extend(rebased)
            offset = max((index for card in rebased for index in card.placements), default=offset)
        return Deck(cards=cards)
