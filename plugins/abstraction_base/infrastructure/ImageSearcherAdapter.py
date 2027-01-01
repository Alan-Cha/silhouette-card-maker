from __future__ import annotations

from abc import abstractmethod
from dataclasses import replace
from typing import Any
from httpx import HTTPStatusError, RequestError, Response

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherPort import ImageSearcherLike
from plugins.abstraction_base.infrastructure.ImageManipulation import InvalidImageData, validate_image_bytes
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_REQUEST_POLICY, perform_web_request


class ImageSearcher(ImageSearcherLike[C]):
    async def prepare_image_data(self, data: bytes) -> bytes | None:
        if not data:
            return None
        return data

    async def image_data_from_response(self, response: Response | None) -> bytes | None:
        return await self.prepare_image_data(response.content) if response is not None else None

    async def download_image_data(self, url: str | None, fallback_url: str | None = None, **request_options: Any) -> bytes | None:
        if not fallback_url or fallback_url == url:
            response = await perform_web_request(url, **request_options)
            return await self.image_data_from_response(response)

        # The HTTP helper knows transport status, not artwork integrity.
        invalid_error = None
        transport_error = None
        policy = request_options.get('policy', DEFAULT_REQUEST_POLICY)
        # Suppress intermediate HTTP diagnostics just as the transport-level
        # fallback did. Only report unsuccessful exhaustion of the chain.
        options = {**request_options, 'policy': replace(policy, raise_errors=True)}
        for candidate in (url, fallback_url):
            if not candidate:
                continue
            try:
                response = await perform_web_request(candidate, **options)
                data = await self.image_data_from_response(response)
                if data:
                    return await validate_image_bytes(data)
            except InvalidImageData as error:
                invalid_error = error
            except (HTTPStatusError, RequestError) as error:
                transport_error = error
        if invalid_error is not None:
            raise invalid_error
        if transport_error is not None:
            if policy.raise_errors:
                raise transport_error
            print(f'Issue sending web request: {transport_error}')
        return None

    @abstractmethod
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        """Return candidate artwork for storage, or None if the face is unavailable."""
        raise NotImplementedError
