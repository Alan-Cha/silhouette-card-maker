from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class TTSDeckFormat(DeckFormat[Card]):

    def valid_entry(self, card_line):
        return bool(card_line.get('count') and card_line.get('name'))

    async def parse_entry(self, card_line, index):
        match = self.valid_entry(card_line)
        if match:
            card_name = card_line.get('name')
            card_quantity = card_line.get('count')
            return Card.from_entry(
                id=card_name,
                name=card_name,
                quantity=card_quantity,
                index=index,
            )
    
    def iter_card_entries(self, decklist):
        return loads(decklist)
