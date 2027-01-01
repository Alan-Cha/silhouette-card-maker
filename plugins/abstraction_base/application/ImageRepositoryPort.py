from __future__ import annotations

from abc import abstractmethod
from collections.abc import Sequence

from typing import Protocol, TypeVar

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardImage import CardImage


C_contra = TypeVar("C_contra", bound=Card, contravariant=True)


class ImageRepositoryLike(Protocol[C_contra]):
    """Retrieve artwork and persist copies. Batch writes return per-card outcomes."""

    @abstractmethod
    async def get_image(self, card: C_contra, face: CardFace = CardFace.FRONT) -> CardImage | None:
        ...

    @abstractmethod
    async def save_image(self, card: C_contra) -> None:
        ...


    @abstractmethod
    async def save_images(self, cards: Sequence[C_contra]) -> list[BaseException | None]:
        """Persist a batch without internal filename collisions.

        Return one failure or None per input card, in input order.
        Cancellation of the entire operation propagates.
        """
        ...
