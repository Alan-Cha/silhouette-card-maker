from base64 import b64decode
from binascii import Error as Base64Error
from struct import error as StructError, iter_unpack

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import Card


class YDKEDeckFormat(DeckFormat[Card]):
    accepts_inline = True

    @staticmethod
    def decode_passcodes(base64_string):
        try:
            return [value for (value,) in iter_unpack('<I', b64decode(base64_string, validate=True))]
        except (Base64Error, StructError, ValueError) as error:
            raise ValueError('Invalid YDKE card passcodes') from error

    def iter_card_entries(self, decklist):
        decklist = decklist.strip()
        if len(decklist) >= 2 and decklist[0] == decklist[-1] == '"':
            decklist = decklist[1:-1]
        if not decklist.startswith('ydke://'):
            raise ValueError('A YDKE decklist must start with ydke://')
        components = decklist[len('ydke://'):].split('!')
        if len(components) == 4 and components[-1] == '':
            components.pop()
        if len(components) != 3:
            raise ValueError('A YDKE decklist requires main, extra and side deck components')
        for component in components:
            yield from self.decode_passcodes(component)

    async def parse_entry(self, card_line, index):
        if not isinstance(card_line, int):
            return None
        return Card.from_entry(id=card_line, name=card_line, quantity=1, index=index)
