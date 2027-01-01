from __future__ import annotations

from re import sub
from urllib.parse import quote

from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageManipulation import DEFAULT_IMAGE_FORMAT, prepare_portrait_image
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request, memoized_lookup

SWUDB_NAME_URL_TEMPLATE = 'https://swudb.com/api/search/{NAME}{TITLE_QUERY}?grouping=cards&sortorder=setno&sortdir=desc'
SWUDB_ART_URL_TEMPLATE  = 'https://swudb.com/images/cards/{CARD_REF}'

class SWUDBImageSearcher(ImageSearcher[StarWarsUnlimitedCard]):

    async def find_image_data(self, card: StarWarsUnlimitedCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        title_query = '' if not card.title else f' title:"{quote(card.title, safe="")}"'
        url = SWUDB_NAME_URL_TEMPLATE.format(NAME=quote(str(card.name), safe=""), TITLE_QUERY=title_query)

        async def lookup():
            response = await perform_web_request(url)
            printings = (decode_json_response(response, url).get('printings') or []) if response is not None else []
            return printings[0] if printings else None

        printing = await memoized_lookup(('swu-printing', url), lookup)
        if printing is None:
            return None

        image_path = ''
        match face:
            case CardFace.FRONT:
                image_path = printing.get('frontImagePath')
            case CardFace.BACK:
                image_path = printing.get('backImagePath')

        if not image_path:
            return None
        image_url = SWUDB_ART_URL_TEMPLATE.format(CARD_REF=sub('.+cards/', '', image_path))

        return await self.image_data_from_response(await perform_web_request(image_url))

    async def prepare_image_data(self, data: bytes) -> bytes | None:
        return await prepare_portrait_image(data, rotation=90, output_format=DEFAULT_IMAGE_FORMAT)
