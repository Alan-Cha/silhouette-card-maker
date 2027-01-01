from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.final_fantasy.domain.FinalFantasyCard import FinalFantasyCard

class UntapDeckFormat(RegexDeckFormat[FinalFantasyCard]):

    PATTERN = compile(r'^(\d+)\s(.+)\s\((.+)\)$') # '{Quantity} {Name} ({Serial Code})'

    async def extract_card(self, match, index):
        quantity = int(match.group(1))
        name = match.group(2).strip()
        card_code = match.group(3).strip()
        return FinalFantasyCard.from_card_data(
            serial_code=card_code,
            name=name,
            quantity=quantity,
            index=index,
            category=None,
        )
