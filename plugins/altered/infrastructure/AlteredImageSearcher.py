from __future__ import annotations


from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

ALTERED_API_TEMPLATE = 'https://cards.alteredcore.org/api/cards?reference={CARD_ID}'
ALTERED_IMAGE_TEMPLATE = 'https://cdn.alteredcore.org/cards/en/{SET}/{CARD_ID}.webp'

class AlteredImageSearcher(ImageSearcher[Card]):

    async def find_image_data(self, card: Card, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        url = ALTERED_API_TEMPLATE.format(CARD_ID=card.id)
        api_response = await perform_web_request(url)

        if api_response != None:

            members = decode_json_response(api_response, url).get('member') or []
            if not members:
                return None
            card_of_response = members[0]

            card_set = (card_of_response.get('set') or {}).get('reference')
            card_id = card_of_response.get('reference')
            if not card_set or not card_id:
                return None
            image_url = ALTERED_IMAGE_TEMPLATE.format(SET=card_set,CARD_ID=card_id)

            return await self.download_image_data(image_url)
