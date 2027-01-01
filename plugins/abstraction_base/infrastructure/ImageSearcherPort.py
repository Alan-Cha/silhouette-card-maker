from __future__ import annotations

from abc import abstractmethod

from typing import Protocol, TypeVar

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace


C_contra = TypeVar("C_contra", bound=Card, contravariant=True)


class ImageSearcherLike(Protocol[C_contra]):
    """Return native artwork bytes or None when unavailable. Provider transport policies apply."""

    @abstractmethod
    async def find_image_data(self, card: C_contra, face: CardFace = CardFace.FRONT) -> bytes | None:
        ...
