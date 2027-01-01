from __future__ import annotations

from abc import abstractmethod

from typing import Protocol, TypeVar

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardImage import CardImage


C_contra = TypeVar("C_contra", bound=Card, contravariant=True)


class ImageRepositoryLike(Protocol[C_contra]):
    """Retrieve artwork (None if missing) and persist physical copies; write failures propagate."""

    @abstractmethod
    async def get_image(self, card: C_contra, face: CardFace = CardFace.FRONT) -> CardImage | None:
        ...

    @abstractmethod
    async def save_image(self, card: C_contra) -> None:
        ...
