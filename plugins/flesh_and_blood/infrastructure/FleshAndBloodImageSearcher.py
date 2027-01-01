from __future__ import annotations

from re import sub

from plugins.flesh_and_blood.domain.FleshAndBloodCard import FleshAndBloodCard
from plugins.flesh_and_blood.domain.Pitch import Pitch
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request, memoized_lookup

FLESH_AND_BLOOD_API_URL_TEMPLATE = 'https://api.cardvault.fabtcg.com/carddb/api/v1/advanced-search/?name={CARD_NAME}{PITCH}'

class FleshAndBloodImageSearcher(ImageSearcher[FleshAndBloodCard]):
    async def find_image_data(self, card: FleshAndBloodCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        print(card.id, face)
        sanitized = sub(r'[^A-Za-z0-9 ]+', '', card.name)
        slugified = sub(r'\s+', '+', sanitized).lower()
        pitch_argument = f'&pitch_lookup=exact&pitch={card.pitch.value}' if card.pitch != Pitch.NONE else ''
        
        url = FLESH_AND_BLOOD_API_URL_TEMPLATE.format(CARD_NAME=slugified, PITCH=pitch_argument)

        async def lookup():
            response = await perform_web_request(url)
            results = (response.json().get('results') or []) if response is not None else []
            return results[0] if results else None

        card_from_response = await memoized_lookup(('fab-printing', url), lookup)
        if card_from_response is not None:

            card_faces = card_from_response.get('faces', [{}, {}])
            match face:
                case CardFace.FRONT:
                    if len(card_faces) < 1: return None
                case CardFace.BACK: 
                    if len(card_faces) < 2: return None

            image_url = card_faces[1 if face == CardFace.BACK else 0].get('image', {}).get('large', None)

            if image_url != None:
                return await self.download_image_data(image_url)
