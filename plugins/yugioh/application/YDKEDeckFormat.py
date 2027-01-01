from base64 import b64decode
from struct import iter_unpack

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card

class YDKEDeckFormat(DeckFormat[Card]):
    accepts_inline = True

    
    @staticmethod
    def decode_passcodes(base64_string):
        return [value for (value,) in iter_unpack('<I', b64decode(base64_string))]

    def iter_card_entries(self, decklist):
        decklist = decklist.strip().replace('"', '')
        components = decklist[len("ydke://"):].split('!')
        for component in (components[0], components[1], components[2]):
            for card in self.decode_passcodes(component):
                yield card

    def valid_entry(self, card_line):
        return isinstance(card_line, int)

    async def parse_entry(self, card_line, index):
        if not self.valid_entry(card_line):
            return None
        return Card.from_entry(id=card_line, name=card_line, quantity=1, index=index)
