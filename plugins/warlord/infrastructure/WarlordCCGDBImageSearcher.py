from __future__ import annotations

from urllib.parse import quote_plus

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

WARLORD_CCG_DB_API_URL_TEMPLATE = 'https://warlordccgdb.com/api/cards?search={CARD_NAME}&page=1&pageSize=25&sortBy=name&sortDir=asc'
WARLORD_CCG_DB_IMAGE_URL_TEMPLATE = 'https://warlordccgdb.com/api/images/{IMAGE_PATH}'

class WarlordCCGDBImageSearcher(ImageSearcher[Card]):
    async def find_image_data(self, card: Card, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        print(card.id)

        query_url = WARLORD_CCG_DB_API_URL_TEMPLATE.format(CARD_NAME=quote_plus(str(card.id)))
        request_response = await perform_web_request(query_url)

        if request_response is None:
            return None
        cards = decode_json_response(request_response, query_url).get('items') or []
        image_path = (cards[0] or {}).get('imagePath') if cards else None
        if not isinstance(image_path, str) or not image_path.strip():
            return None
        return await self.download_image_data(WARLORD_CCG_DB_IMAGE_URL_TEMPLATE.format(IMAGE_PATH=image_path))
