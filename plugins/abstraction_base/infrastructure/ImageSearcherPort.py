from __future__ import annotations

from abc import abstractmethod

from typing import Protocol, TypeVar

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace


C_contra = TypeVar("C_contra", bound=Card, contravariant=True)


class ImageSearcherLike(Protocol[C_contra]):
    """Return a provider-prepared image candidate, or None for an unavailable face.

    Storage validates candidates and infers their extension. An adapter may
    also validate early for its own retries or fallback selection. Provider,
    metadata-resolution, transport, and image-preparation failures may raise
    exceptions for the use case's configured error policy.
    """

    @abstractmethod
    async def find_image_data(self, card: C_contra, face: CardFace = CardFace.FRONT) -> bytes | None:
        ...
