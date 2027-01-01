from abc import abstractmethod
from typing import Protocol
from plugins.riftbound.domain.RiftboundCard import RiftboundCard


class CardNumberResolverLike(Protocol):
    @abstractmethod
    async def get_card_number(self, card: RiftboundCard) -> str | None:
        ...
