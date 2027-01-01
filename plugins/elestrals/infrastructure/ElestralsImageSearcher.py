from __future__ import annotations

from re import findall

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request

ELESTRALS_URL_TEMPLATE = 'https://collect.elestrals.com/cards/{CARD_ID}'
ELESTRALS_IMAGE_PATTERN = r'https://res\.cloudinary\.com/drmapg0vi/image/upload/[^"\'<> ]+'

class ElestralsImageSearcher(ImageSearcher[C]):
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        print(card.id)

        request_response = await perform_web_request(ELESTRALS_URL_TEMPLATE.format(CARD_ID=card.id))
        
        if request_response != None:
            website_body = request_response.text

            match = findall(ELESTRALS_IMAGE_PATTERN, website_body)

            if match:
                for image_url in match:
                    if "NoWatermark" in image_url: break
                return await self.download_image_data(image_url.removesuffix('\\'))
