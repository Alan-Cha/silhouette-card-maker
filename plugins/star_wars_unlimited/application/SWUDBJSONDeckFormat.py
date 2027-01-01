from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard

from plugins.star_wars_unlimited.application.CardMetadataPort import CardMetadataLike

class SWUDBJSONDeckFormat(DeckFormat[StarWarsUnlimitedCard]):

    def __init__(self, metadata_searcher: CardMetadataLike):
        self.metadata_searcher = metadata_searcher
        super().__init__()

    def valid_entry(self, card_line):
        return bool(card_line.get('id') and card_line.get('count'))

    async def parse_entry(self, card_line, index):
        is_card_line = self.valid_entry(card_line)
        if is_card_line:
            card_id = card_line.get('id')
            card_quantity = card_line.get('count')
            card = StarWarsUnlimitedCard.from_entry(id=card_id, name=None, title=None,
                                                    quantity=card_quantity, index=index)
            resolved = await self.metadata_searcher.get_card_name_and_title(card)
            if resolved is None:
                return None
            card_name, card_title = resolved
            return StarWarsUnlimitedCard.from_card_data(card_name, card_title, card_quantity, index)
    
    def iter_card_entries(self, decklist):
        data = loads(decklist)
        return ([data.get('leader') or {}, data.get('base') or {}]
                + data.get('deck', []) + data.get('sideboard', []))
