from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.flesh_and_blood.domain.FleshAndBloodCard import FleshAndBloodCard
from plugins.flesh_and_blood.domain.Pitch import Pitch

class FabraryDeckFormat(RegexDeckFormat[FleshAndBloodCard]):

    PATTERN = compile(r'(\d+)x\s+([^(]+?)(?:\s+\((red|yellow|blue)\))?$') # '{quantity}x {name} {pitch?}' where pitch is optional

    async def extract_card(self, match, index):
        quantity = int(match.group(1).strip())
        name = match.group(2).strip()
        pitch = Pitch[match.group(3).upper()] if match.group(3) else Pitch.NONE
        return FleshAndBloodCard.from_card_data(name, quantity, index, pitch)
