from dataclasses import replace
from urllib.parse import urljoin


from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher
from plugins.abstraction_base.infrastructure.ImageManipulation import prepare_portrait_image
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, memoized_lookup, perform_web_request
from plugins.arkham_horror_lcg.domain.ArkhamCard import ArkhamCard
from plugins.arkham_horror_lcg.infrastructure.ProviderConfig import API_BASE, ARKHAM_JSON_HEADERS, ARKHAM_POLICY


def image_url(path: str | None) -> str | None:
    return urljoin('https://arkhamdb.com', path) if path else None


async def resolve_card(card: ArkhamCard) -> ArkhamCard:
    async def load():
        url = f'{API_BASE}/card/{card.id}.json'
        response = await perform_web_request(url, policy=ARKHAM_POLICY, headers=ARKHAM_JSON_HEADERS)
        if response is None:
            raise ValueError(f'No metadata available for card "{card.id}"')
        data = decode_json_response(response, url)
        if not isinstance(data, dict):
            raise ValueError(f'Invalid ArkhamDB metadata for card "{card.id}"')
        return data
    data = await memoized_lookup(('arkhamdb-card', card.id), load)
    back = data.get('backimagesrc') or (data.get('linked_card') or {}).get('imagesrc')
    return replace(card, name=data.get('name') or card.id,
                   image_url=image_url(data.get('imagesrc')), back_image_url=image_url(back),
                   double_sided=bool(data.get('double_sided')))


class ArkhamDBImageSearcher(DirectImageSearcher[ArkhamCard]):
    request_policy = ARKHAM_POLICY

    def get_image_url(self, card: ArkhamCard, face: CardFace) -> str | None:
        url = card.image_url if face == CardFace.FRONT else card.back_image_url
        if not url:
            if face == CardFace.FRONT:
                raise ValueError(f'No image available for card "{card.id}"')
            if card.double_sided:
                print(f'Warning: "{card.name}" ({card.id}) is double-sided but has no back image available yet.')
            return None
        return url

    async def prepare_image_data(self, data: bytes) -> bytes | None:
        return await prepare_portrait_image(data, rotation=-90, output_format='PNG')
