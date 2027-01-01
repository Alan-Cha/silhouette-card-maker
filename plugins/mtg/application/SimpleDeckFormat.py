from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class SimpleDeckFormat(DeckFormat[MTGCard]):
    async def parse_entry(self, card_line, index):
        if not card_line.strip():
            return None
        return MTGCard.from_card_data(card_line, 1, index)
