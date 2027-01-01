from re import compile, sub

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class DeckstatsDeckFormat(RegexDeckFormat[MTGCard]):
    PATTERN = compile(r'^(\d+)\s+(?:\[(\w+)?#([^\]]+)\]\s+)?(.+)$')

    strip_entries = True
    positive_quantity_group = 1

    async def extract_card(self, match, index):
        quantity, set_code, collector_number, name = match.groups()
        name = sub(r'\s*#!.*$', '', name.strip())
        return MTGCard.from_card_data(name, quantity, index, set_code, collector_number)
