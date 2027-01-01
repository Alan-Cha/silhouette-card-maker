from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

YGOPRODECK_URL_TEMPLATE = 'https://images.ygoprodeck.com/images/cards/{card_id}.jpg'

class YGOProDeckImageSearcher(DirectImageSearcher[C]):
    url_template = YGOPRODECK_URL_TEMPLATE
