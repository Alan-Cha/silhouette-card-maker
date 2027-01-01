from plugins.cyberpunk.application.PrintingResolverPort import PrintingResolverLike
from plugins.cyberpunk.domain.CardPrinting import CardPrinting
from plugins.cyberpunk.infrastructure.NetdeckCardLookup import lookup_default_printing


class CyberpunkPrintingSearcher(PrintingResolverLike):
    async def find_default_printing(self, card_name: str) -> CardPrinting | None:
        return await lookup_default_printing(card_name)
