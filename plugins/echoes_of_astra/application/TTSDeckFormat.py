from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class TTSDeckFormat(DeckFormat[Card]):

    async def parse_entry(self, card_line, index):
        if card_line.get('count') and card_line.get('name'):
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
