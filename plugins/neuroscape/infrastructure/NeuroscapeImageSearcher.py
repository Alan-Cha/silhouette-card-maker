from __future__ import annotations


from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request, DEFAULT_WEB_HEADERS

NEUROSCAPE_API_URL = 'https://api.admin.carde.io/api/v2/deckbuilder/cards/search-with-filters/'
NEUROSCAPE_REFERER = 'https://playneuroscape.com/'
NEUROSCAPE_PAYLOAD_TEMPLATE = {
    'game_id': 134,
    'query': 'CARD NAME',
    'filters': {},
    'sort_by': 'name',
    'sort_order': 'asc',
    'limit': 50,
    'offset': 0
}

class NeuroscapeImageSearcher(ImageSearcher[C]):
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        request_headers = dict(DEFAULT_WEB_HEADERS)
        request_headers['referer'] = NEUROSCAPE_REFERER

        request_payload = dict(NEUROSCAPE_PAYLOAD_TEMPLATE)
        request_payload['query'] = card.name

        print(card.name)

        request_response = await perform_web_request(NEUROSCAPE_API_URL,
                                                     method="POST", headers=request_headers,
                                                     json=request_payload)
        
        if request_response != None:
            json_response = decode_json_response(request_response, NEUROSCAPE_API_URL)
            cards = json_response.get('cards') or []
            if not cards:
                return None
            card_from_response = cards[0]

            image_url = card_from_response.get('image_url')

            return await self.download_image_data(image_url, headers=request_headers)
