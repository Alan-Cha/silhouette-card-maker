from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

ASHES_IMAGE_URL_TEMPLATE = 'https://cdn.ashes.live/images/cards/{card_id}.jpg'

class AshesImageSearcher(DirectImageSearcher[C]):
    url_template = ASHES_IMAGE_URL_TEMPLATE
