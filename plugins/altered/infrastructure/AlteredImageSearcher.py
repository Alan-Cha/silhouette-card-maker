from __future__ import annotations


from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request

ALTERED_API_TEMPLATE = 'https://cards.alteredcore.org/api/cards?reference={CARD_ID}'
ALTERED_IMAGE_TEMPLATE = 'https://cdn.alteredcore.org/cards/en/{SET}/{CARD_ID}.webp'

class AlteredImageSearcher(ImageSearcher[Card]):

    async def find_image_data(self, card: Card, face: CardFace = CardFace.FRONT) -> bytes | None:

        api_response = await perform_web_request(ALTERED_API_TEMPLATE.format(CARD_ID=card.id))

        if api_response != None:

            card_of_response = api_response.json().get('member', [{}])[0]

            card_set = card_of_response.get('set', {}).get('reference')
            card_id = card_of_response.get('reference')
            image_url = ALTERED_IMAGE_TEMPLATE.format(SET=card_set,CARD_ID=card_id)

            return await self.download_image_data(image_url)
