from re import compile

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

CHRONO_CORE_IMAGE_URL_TEMPLATE = 'https://cdn.sleeved.gg/cards/chrono-core/{SET_ID}/{CARD_ID}.webp'


class ChronoCoreImageSearcher(DirectImageSearcher[C]):
    CARD_ID_PATTERN = compile(r'^(.+)-(.+)$')

    def get_image_url(self, card: C, face: CardFace) -> str | None:
        if face != CardFace.FRONT:
            return None
        match = self.CARD_ID_PATTERN.match(card.id)
        if match:
            return CHRONO_CORE_IMAGE_URL_TEMPLATE.format(SET_ID=match.group(1), CARD_ID=card.id)
        return None
