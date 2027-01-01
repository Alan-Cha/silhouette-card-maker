from json import loads
from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.abstraction_base.domain.Card import Card

class JSONDeckFormat(RegexDeckFormat[Card]):

    PATTERN = compile(r'.+-.+') # 'SET-NUMBER'

    async def extract_card(self, match, index):
        card_id = match.string
        return Card.from_entry(
            id=card_id,
            name=None,
            quantity=1,
            index=index,
        )
    
    def iter_card_entries(self, decklist):
        for area in loads(decklist)['zones'].values():
            yield from area
