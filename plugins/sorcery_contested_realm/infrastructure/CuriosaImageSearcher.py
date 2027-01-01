from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher


class CuriosaImageSearcher(DirectImageSearcher[SorceryCard]):
    def get_image_url(self, card, face):
        return card.variant_image_url
