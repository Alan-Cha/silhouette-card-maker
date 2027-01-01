from __future__ import annotations

from typing import Mapping, Any

from plugins.final_fantasy.domain.FinalFantasyCard import FinalFantasyCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request

FINAL_FANTASY_API_URL = 'https://fftcg.square-enix-games.com/na/get-cards'

class FinalFantasyImageSearcher(ImageSearcher[FinalFantasyCard]):
    async def find_image_data(self, card: FinalFantasyCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        print(card.name)
        payload = {
            'language': 'en',
            # When a serial code is provided, search by code only — combining name and
            # code with exactmatch returns no results from the FFTCG API.
            'text': '' if card.id else card.name,
            'type': [],
            'element': [],
            'cost': [],
            'rarity': [],
            'power': [],
            'category_1': [card.category] if card.category else [],
            'set': [],
            'multicard': '',
            'ex_burst': '',
            'code': card.id,
            'special': '',
            'exactmatch': 1
        }

        request_response = await perform_web_request(FINAL_FANTASY_API_URL,
                                                    method="POST",
                                                    json=payload)
        
        if request_response != None:
            json_response = request_response.json()
            cards_from_response: Mapping[str, Any] = json_response.get('cards', [])

            image_url = None if not cards_from_response else cards_from_response[0].get('images').get('full')[0]

            if image_url != None:
                return await self.download_image_data(image_url)