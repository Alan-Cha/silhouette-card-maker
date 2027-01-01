from __future__ import annotations

from plugins.final_fantasy.domain.FinalFantasyCard import FinalFantasyCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

FINAL_FANTASY_API_URL = 'https://fftcg.square-enix-games.com/na/get-cards'

class FinalFantasyImageSearcher(ImageSearcher[FinalFantasyCard]):
    async def find_image_data(self, card: FinalFantasyCard, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        print(card.name)
        payload = {
            'language': 'en',
            # When a serial code is provided, search by code only — combining name and
            # code with exactmatch returns no results from the FFTCG API.
            'text': '' if card.serial_code else card.name,
            'type': [],
            'element': [],
            'cost': [],
            'rarity': [],
            'power': [],
            'category_1': [card.category] if card.category else [],
            'set': [],
            'multicard': '',
            'ex_burst': '',
            'code': card.serial_code or '',
            'special': '',
            'exactmatch': 1
        }

        request_response = await perform_web_request(FINAL_FANTASY_API_URL,
                                                    method="POST",
                                                    json=payload)
        
        if request_response is None:
            return None
        cards = decode_json_response(request_response, FINAL_FANTASY_API_URL).get('cards') or []
        if not cards:
            return None
        images = (cards[0].get('images') or {}).get('full') or []
        return await self.download_image_data(images[0]) if images and images[0] else None
