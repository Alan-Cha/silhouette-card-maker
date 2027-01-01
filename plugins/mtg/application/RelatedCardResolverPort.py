from abc import abstractmethod
from typing import Protocol
from plugins.mtg.domain.MTGCard import MTGCard


class RelatedCardResolverLike(Protocol):
    @abstractmethod
    async def related_tokens(self, card: MTGCard) -> list[MTGCard]:
        ...
