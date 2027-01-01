from xml.etree import ElementTree as ET

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class DEKDeckFormat(DeckFormat[MTGCard]):
    def valid_entry(self, card_line):
        try:
            return bool(card_line.get('Name', '').strip() and int(card_line.get('Quantity', '0')) > 0)
        except ValueError:
            return False

    def iter_card_entries(self, decklist):
        return ET.fromstring(decklist.strip()).iter('Cards')

    async def parse_entry(self, entry, index):
        if not self.valid_entry(entry):
            print(f'Warning: invalid card entry: {ET.tostring(entry, encoding="unicode").strip()}')
            return None
        return MTGCard.from_card_data(entry.get('Name'), entry.get('Quantity'), index)
