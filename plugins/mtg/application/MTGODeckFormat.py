from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.mtg.domain.MTGCard import MTGCard


class MTGODeckFormat(RegexDeckFormat[MTGCard]):
    PATTERN = compile(r'^(\d+)\s+(.+)$')

    strip_entries = True
    positive_quantity_group = 1

    async def extract_card(self, match, index):
        quantity, name = match.groups()
        return MTGCard.from_card_data(name, quantity, index)
