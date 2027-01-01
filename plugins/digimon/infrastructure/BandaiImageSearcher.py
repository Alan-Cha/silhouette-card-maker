from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

BANDAI_URL_TEMPLATE = 'https://world.digimoncard.com/images/cardlist/card/{card_id}.png'

class BandaiImageSearcher(DirectImageSearcher[Card]):
    url_template = BANDAI_URL_TEMPLATE
