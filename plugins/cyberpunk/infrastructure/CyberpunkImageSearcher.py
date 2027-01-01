from __future__ import annotations


from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request

CYBERPUNK_API_URL_TEMPLATE = 'https://api.netdeck.gg/api/cards/cyberpunk/{CARD_NAME}?printing={CARD_ID}'

class CyberpunkImageSearcher(ImageSearcher[C]):
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        
        card_response = await perform_web_request(CYBERPUNK_API_URL_TEMPLATE.format(CARD_NAME=card.name, CARD_ID=card.id))


        if card_response != None:
            json_of_response = card_response.json()

            return await self.download_image_data(json_of_response.get('image_url'))
