from __future__ import annotations

from typing import Optional
from re import compile, sub
from urllib.parse import quote
from io import BytesIO

from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageManipulation import DEFAULT_IMAGE_FORMAT
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.ImageManipulation import prepare_for_image_manipulation
from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request, memoized_lookup

SWUDB_NAME_URL_TEMPLATE = 'https://swudb.com/api/search/{NAME}{TITLE_QUERY}?grouping=cards&sortorder=setno&sortdir=desc'
SWUDB_ART_URL_TEMPLATE  = 'https://swudb.com/images/cards/{CARD_REF}'

class SWUDBImageSearcher(ImageSearcher[StarWarsUnlimitedCard]):

    CARD_ID_PATTERN = compile(r'^(.+)-(.+)$')

    async def find_image_data(self, card: StarWarsUnlimitedCard, face: Optional[CardFace] = CardFace.FRONT) -> bytes | None:

        title_query = '' if not card.title else f' title:"{quote(card.title)}"'
        url = SWUDB_NAME_URL_TEMPLATE.format(NAME=card.name, TITLE_QUERY=title_query)

        async def lookup():
            response = await perform_web_request(url)
            printings = (response.json().get('printings') or []) if response is not None else []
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

        card_image = await perform_web_request(image_url) if image_url and image_path else None

        if card_image != None:
            prepared_image = prepare_for_image_manipulation(card_image.content)

            if prepared_image.height < prepared_image.width:
                prepared_image = prepared_image.rotate(90, expand=True)

            image_buffer = BytesIO()
            prepared_image.save(image_buffer, format=DEFAULT_IMAGE_FORMAT)

            return await self.prepare_image_data(image_buffer.getvalue())
