"""Inactive provider retained for possible future support; not selected by the registry."""
from __future__ import annotations

from plugins.riftbound.domain.RiftboundCard import RiftboundCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request

OPEN_RIFT_NAME_API_TEMPLATE = 'https://openrift.app/api/v1/search?q={CARD_NUMBER}'
OPEN_RIFT_IMAGE_API_TEMPLATE = 'https://openrift.app/api/v1/search/named?exact={CARD_NAME}'
OPEN_RIFT_IMAGE_URL_TEMPLATE = 'https://openrift.app/media/cards/{OPEN_RIFT_PRINTING_ID}-full.webp'

class OpenRiftImageSearcher(ImageSearcher[RiftboundCard]):

    async def find_image_data(self, card: RiftboundCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        card_image = None
        if card.name == None:
            card_info_response = await perform_web_request(OPEN_RIFT_NAME_API_TEMPLATE.format(CARD_NUMBER=card.card_number))
            if card_info_response != None:
                card.name = card_info_response.json().get('printings')[1].get('printedName')

        print_response = await perform_web_request(OPEN_RIFT_IMAGE_API_TEMPLATE.format(CARD_NAME=card.name))
        printing_id = None
        if print_response != None:
            prints = print_response.json().get('printings')
            for card_print in prints:
                if card_print.get('language') == 'EN': # Add multilanguage support here
                    printing_id = card_print.get('images')[1].get('imageId')

        if printing_id != None:
            card_image = await perform_web_request(OPEN_RIFT_IMAGE_URL_TEMPLATE.format(OPEN_RIFT_PRINTING_ID=printing_id))

        if card_image != None:
            return await self.image_data_from_response(card_image)