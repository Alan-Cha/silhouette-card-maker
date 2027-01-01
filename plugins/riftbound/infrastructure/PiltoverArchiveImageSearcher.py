from __future__ import annotations

from re import sub, compile

from plugins.riftbound.domain.RiftboundCard import RiftboundCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher


PILTOVER_URL_TEMPLATE = 'https://cdn.piltoverarchive.com/cards/{CARD_NUMBER}.webp'

class PiltoverArchiveImageSearcher(ImageSearcher[RiftboundCard]):

    ALTERNATE_ART_PATTERN = compile(r'^([A-Z0-9]+-\d+)a$')

    async def find_image_data(self, card: RiftboundCard, face: CardFace = CardFace.FRONT) -> bytes | None:

        if card.card_number is None:
            return None
        match = self.ALTERNATE_ART_PATTERN.search(card.card_number)
        fallback_url = None if not match else PILTOVER_URL_TEMPLATE.format(CARD_NUMBER=match.group(1))
        return await self.download_image_data(PILTOVER_URL_TEMPLATE.format(CARD_NUMBER=card.card_number), fallback_url)
