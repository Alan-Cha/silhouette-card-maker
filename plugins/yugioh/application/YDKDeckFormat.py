from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class YDKDeckFormat(DeckFormat[Card]):

    DECK_SECTIONS = {"#main": [], "#extra": [], "!side": []}

    def valid_entry(self, card_line):
        return card_line.isdigit()

    
    def iter_card_entries(self, decklist):
        return decklist.splitlines() if isinstance(decklist, str) else decklist

    async def parse_entry(self, card_line, index):
        if not self.valid_entry(card_line):
            return None
        return Card.from_entry(id=card_line, name=card_line, quantity=1, index=index)
