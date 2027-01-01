from typing import Protocol
from plugins.abstraction_base.domain.Card import Card
from plugins.cyberpunk.domain.CardPrinting import CardPrinting


class PrintingResolverLike(Protocol):
    async def find_printing(self, card: Card, print_number: str) -> CardPrinting | None:
        ...
