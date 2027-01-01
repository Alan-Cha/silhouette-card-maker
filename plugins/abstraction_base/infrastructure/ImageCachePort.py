from __future__ import annotations

from abc import abstractmethod

from typing import Protocol

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardImage import CardImage

class ImageCacheLike(Protocol):
    """Retrieve cached artwork or None; writes require raw bytes or a CardImage."""

    @abstractmethod
    async def get_cached_image(self, card_id: str | int, face: CardFace = CardFace.FRONT) -> CardImage | None:
        ...

    @abstractmethod
    async def save_cached_image(self, card_id: str | int, image: CardImage | bytes, face: CardFace = CardFace.FRONT) -> None:
        ...
