from plugins.riftbound.domain.RiftboundCard import RiftboundCard, base_artwork_number
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher


class RiftManaImageSearcher(DirectImageSearcher[RiftboundCard]):
    url_template = 'https://riftmana.com/wp-content/uploads/Cards/{card_id}.webp'

    def get_image_url(self, card: RiftboundCard, face: CardFace) -> str | None:
        if face == CardFace.FRONT and card.card_number is not None:
            return self.url_template.format(card_id=str(card.id))
        return None

    def get_fallback_url(self, card: RiftboundCard, face: CardFace) -> str | None:
        if face != CardFace.FRONT or card.card_number is None:
            return None
        number = base_artwork_number(str(card.id))
        return self.url_template.format(card_id=number) if number else None
