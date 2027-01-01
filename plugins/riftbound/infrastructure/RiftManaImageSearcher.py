from __future__ import annotations

from re import sub, compile

from plugins.riftbound.domain.RiftboundCard import RiftboundCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher


RIFTMANA_URL_TEMPLATE = 'https://riftmana.com/wp-content/uploads/Cards/{CARD_NUMBER}.webp'

class RiftManaImageSearcher(ImageSearcher[RiftboundCard]):

    ALTERNATE_ART_PATTERN = compile(r'^([A-Z0-9]+-\d+)a$')

    async def find_image_data(self, card: RiftboundCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        if card.card_number is not None:
            match = self.ALTERNATE_ART_PATTERN.search(card.id)
            fallback_url = None if not match else RIFTMANA_URL_TEMPLATE.format(CARD_NUMBER=match.group(1))
            return await self.download_image_data(RIFTMANA_URL_TEMPLATE.format(CARD_NUMBER=card.id), fallback_url)
