from __future__ import annotations

from abc import abstractmethod
from typing import Any
from httpx import Response

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherPort import ImageSearcherLike
from plugins.abstraction_base.infrastructure.ImageManipulation import validate_image_bytes
from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request


class ImageSearcher(ImageSearcherLike[C]):
    validate_image_payloads = False

    async def prepare_image_data(self, data: bytes) -> bytes | None:
        if not data:
            return None
        return await validate_image_bytes(data) if self.validate_image_payloads else data

    async def image_data_from_response(self, response: Response | None) -> bytes | None:
        return await self.prepare_image_data(response.content) if response is not None else None

    async def download_image_data(self, url: str | None, fallback_url: str | None = None, **request_options: Any) -> bytes | None:
        response = await perform_web_request(url, fallback_url=fallback_url, **request_options)
        return await self.image_data_from_response(response)

    @abstractmethod
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        """Return the provider's artwork bytes, or None when unavailable."""
        raise NotImplementedError
