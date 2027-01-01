from abc import abstractmethod
from typing import Protocol

from plugins.cyberpunk.domain.CardPrinting import CardPrinting


class PrintingResolverLike(Protocol):
    @abstractmethod
    async def find_default_printing(self, card_name: str) -> CardPrinting | None:
        """Return the unique, valid provider-selected printing for the exact full card name.

        Return None if the name or default identity cannot be resolved, or the
        provider is unavailable. Missing artwork alone does not prevent
        resolution. Malformed provider responses and transport errors may
        propagate according to the provider's request policy.
        """
        ...
