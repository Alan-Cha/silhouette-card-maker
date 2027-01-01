from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class YDKDeckFormat(DeckFormat[Card]):

    def iter_card_entries(self, decklist):
        return decklist.splitlines() if isinstance(decklist, str) else decklist

    async def parse_entry(self, card_line, index):
        if not card_line.isdigit():
            return None
        return Card.from_entry(id=card_line, name=card_line, quantity=1, index=index)
