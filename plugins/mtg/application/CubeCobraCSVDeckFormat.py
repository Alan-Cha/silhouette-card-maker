from csv import DictReader
from io import StringIO

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class CubeCobraCSVDeckFormat(DeckFormat[MTGCard]):
    def valid_entry(self, card_line):
        return bool((card_line.get('name') or '').strip())

    async def parse_entry(self, card_line, index):
        if not self.valid_entry(card_line):
            return None
        front_url = card_line.get('image URL')
        return MTGCard.from_card_data(
            card_line.get('name'), 1, index,
            card_line.get('Set'), card_line.get('Collector Number'),
            front_url, card_line.get('image Back URL') if front_url else '',
        )

    def iter_card_entries(self, decklist):
        return DictReader(StringIO(decklist))
