from __future__ import annotations


from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request, memoized_lookup

ECHOES_OF_ASTRA_URL = 'https://api.echoesofastra.com/getallcards?allowPrivate=false&accessKey=fjli32j3inrld'

class EchoesOfAstraImageSearcher(ImageSearcher[Card]):

    async def find_image_data(self, card: Card, face: CardFace = CardFace.FRONT) -> bytes | None:

        async def load_catalog():
            response = await perform_web_request(ECHOES_OF_ASTRA_URL)
            if response is None:
                return None
            return {row.get('cardName'): row.get('cardImageLargeUrl') for row in response.json()}

        catalog = await memoized_lookup(('echoes-catalog', ECHOES_OF_ASTRA_URL), load_catalog)
        if catalog is None:
            return None
        image_url = catalog.get(card.id)
        return await self.download_image_data(image_url) if image_url else None
