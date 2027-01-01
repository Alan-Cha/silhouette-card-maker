from re import compile, IGNORECASE

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.lorcana.domain.LorcanaCard import LorcanaCard

class DreambornDeckFormat(RegexDeckFormat[LorcanaCard]):

    PATTERN = compile(r'(\d+)x?\s+(.+)', IGNORECASE) # '{Quantity} {Name}' or '{Quantity}x {Name}'

    async def extract_card(self, match, index):
        quantity = int(match.group(1))
        name = match.group(2).strip()
        enchanted = '*E*' in name
        name = name.replace('*E*', '').strip()
        if not name:
            return None
        return LorcanaCard.from_card_data(name, quantity, index, enchanted)
