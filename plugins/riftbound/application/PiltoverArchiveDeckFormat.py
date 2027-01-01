from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.riftbound.domain.RiftboundCard import RiftboundCard

class PiltoverArchiveDeckFormat(RegexDeckFormat[RiftboundCard]):

    PATTERN = compile(r'^(\d+) (.+)$') # '{Quantity} {Card Name}'

    async def extract_card(self, match, index):
        quantity = int(match.group(1))
        name = match.group(2)

        return RiftboundCard.from_entry(
            id=name,
            name=name,
            quantity=quantity,
            index=index,
            card_number=None,
        )
