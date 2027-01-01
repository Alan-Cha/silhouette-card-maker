from re import compile
from xml.etree import ElementTree

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.final_fantasy.domain.FinalFantasyCard import FinalFantasyCard

class OCTGNDeckFormat(DeckFormat[FinalFantasyCard]):

    PATTERN = compile(r'^(.+?)\s*\(([^)]+)\)$')  # 'Name (Category)'

    def match_entry(self, card_line):
        return self.PATTERN.match(card_line.get('text') or '') if card_line.get('qty', 1) else None

    async def parse_entry(self, card_line, index):
        match = self.match_entry(card_line)
        if match:
            quantity = card_line.get('qty', 1)
            name = match.group(1).strip()
            category = match.group(2).strip()
            return FinalFantasyCard.from_entry(
                id=name,
                name=name,
                quantity=quantity,
                index=index,
                category=category,
            )
    
    def iter_card_entries(self, decklist):
        return ElementTree.fromstring(decklist).findall('section/card')
