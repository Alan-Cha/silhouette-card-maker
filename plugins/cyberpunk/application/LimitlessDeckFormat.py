from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.abstraction_base.domain.Card import Card
from plugins.cyberpunk.application.PrintingResolverPort import PrintingResolverLike

class LimitlessDeckFormat(RegexDeckFormat[Card]):

    PATTERN = compile(r'^(\d+)\s+(.+)\s+(.+)$') # '{Quantity} {Name} {Card Number}'

    def __init__(self, printing_searcher: PrintingResolverLike):
        self.printing_searcher = printing_searcher
        super().__init__()

    async def extract_card(self, match, index):
        card_printing = match.group(3).strip()
        card_name = match.group(2).strip()
        card_quantity = int(match.group(1).strip())
        card = Card.from_entry(
            id=card_printing,
            name=card_name,
            quantity=card_quantity,
            index=index,
        )
        card_printing = await self.printing_searcher.find_printing(card, card_printing)
        if card_printing != None:
            card.id = card_printing.printing_id
            card.name = card_printing.slug
        return card
