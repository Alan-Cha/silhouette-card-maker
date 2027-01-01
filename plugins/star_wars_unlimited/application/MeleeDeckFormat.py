from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard


class MeleeDeckFormat(RegexDeckFormat[StarWarsUnlimitedCard]):

    PATTERN = compile(r'^(\d+)\s*\|\s*([\w\'\-]+(?:\s+[\w\'\-]+)*)\s*(?:\|\s*(.+))?$') # '{Quantity} {Name} | {Title}'

    async def extract_card(self, match, index):
        name = match.group(2).strip()
        title = match.group(3).strip() if match.group(3) else ''
        quantity = int(match.group(1).strip())
        return StarWarsUnlimitedCard.from_card_data(name, title, quantity, index)
