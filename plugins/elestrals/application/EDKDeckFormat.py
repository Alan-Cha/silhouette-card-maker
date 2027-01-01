from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class EDKDeckFormat(DeckFormat[Card]):

    async def parse_entry(self, card_line, index):
        if card_line.get('card'):
            card_id = card_line.get('card')
            return Card.from_entry(
                id=card_id,
                name=None,
                quantity=1,
                index=index,
            )
    
    def iter_card_entries(self, decklist):
        data = loads(decklist)
        return data.get('mainDeck', []) + data.get('spiritDeck', [])
