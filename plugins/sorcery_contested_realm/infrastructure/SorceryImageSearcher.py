from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher


class SorceryImageSearcher(DirectImageSearcher[SorceryCard]):
    def get_image_url(self, card: SorceryCard, face: CardFace) -> str | None:
        if face != CardFace.FRONT:
            return None
        return card.variant_image_url
