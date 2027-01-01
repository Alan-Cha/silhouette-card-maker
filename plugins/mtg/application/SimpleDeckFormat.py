from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class SimpleDeckFormat(DeckFormat[MTGCard]):
    def valid_entry(self, card_line):
        return bool(card_line.strip())

    async def parse_entry(self, card_line, index):
        if not self.valid_entry(card_line):
            return None
        return MTGCard.from_card_data(card_line, 1, index)
