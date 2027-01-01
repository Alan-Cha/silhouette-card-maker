from __future__ import annotations

from re import sub

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

GRAND_ARCHIVE_CARD_URL_TEMPLATE = 'https://api.gatcg.com/cards/{NAME}'
GRAND_ARCHIVE_CARD_ART_URL_TEMPLATE = 'https://api.gatcg.com/{CARD_ART_SUFFIX}'

class GrandArchiveImageSearcher(ImageSearcher[C]):
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        print(card.name)
        sanitized = sub(r'[^A-Za-z0-9 \-]+', '', card.name)
        slugified = sub(r'\s+', '-', sanitized).lower()
        url = GRAND_ARCHIVE_CARD_URL_TEMPLATE.format(NAME=slugified)
        name_response = await perform_web_request(url)

        editions = (decode_json_response(name_response, url).get('editions') or []) if name_response is not None else []
        card_art_suffix = editions[0].get('image') if editions else None
        if card_art_suffix:
            card_art_suffix = card_art_suffix.lstrip('/')
    
        if card_art_suffix != None:
            return await self.download_image_data(GRAND_ARCHIVE_CARD_ART_URL_TEMPLATE.format(CARD_ART_SUFFIX=card_art_suffix))
