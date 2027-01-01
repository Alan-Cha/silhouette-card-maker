from __future__ import annotations

from typing import Mapping, Any
from re import sub

from plugins.lorcana.domain.LorcanaCard import LorcanaCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

LORCAST_API_URL_TEMPLATE = 'https://api.lorcast.com/v0/cards/search?q={CARD_NAME}{ENCHANTED}'

class LorcastImageSearcher(ImageSearcher[LorcanaCard]):

    async def find_image_data(self, card: LorcanaCard, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        print(card.name)
        slugified = sub(r'[^\w]', '+', card.name)
        enchanted_argument = '+rarity:enchanted' if card.enchanted else ''

        api_url = LORCAST_API_URL_TEMPLATE.format(CARD_NAME=slugified, ENCHANTED=enchanted_argument)
        request_response = await perform_web_request(api_url)
        
        if request_response != None:
            json_response = decode_json_response(request_response, api_url)
            results = json_response.get('results') or []
            card_from_response: Mapping[str, Any] = results[0] if results else {}

            image_uris = (card_from_response.get('image_uris') or {}).get('digital') or {}

            image_url = None
            if 'large' in image_uris:
                image_url = image_uris.get('large')
            elif 'medium' in image_uris:
                image_url = image_uris.get('medium')
            elif 'small' in image_uris:
                image_url = image_uris.get('small')

            if image_url != None:
                return await self.download_image_data(image_url)
