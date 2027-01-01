

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher
from plugins.abstraction_base.infrastructure.ImageManipulation import prepare_portrait_image
from plugins.lotr_lcg.domain.LotRCard import LotRCard
from plugins.lotr_lcg.infrastructure.RingsDBClient import RINGSDB_POLICY


class LotRImageSearcher(DirectImageSearcher[LotRCard]):
    request_policy = RINGSDB_POLICY

    def get_image_url(self, card: LotRCard, face: CardFace) -> str | None:
        url = card.image_url if face == CardFace.FRONT else card.back_image_url
        if not url:
            if face == CardFace.FRONT:
                raise ValueError(f'No image available for card "{card.card_code}" ({card.name})')
            return None
        return url

    async def prepare_image_data(self, data: bytes) -> bytes | None:
        return await prepare_portrait_image(data, rotation=-90, exif_orientation=True)
