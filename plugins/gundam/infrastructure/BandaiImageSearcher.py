from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

BANDAI_URL_TEMPLATE = 'https://www.gundam-gcg.com/en/images/cards/card/{card_id}.webp'

class BandaiImageSearcher(DirectImageSearcher[Card]):
    url_template = BANDAI_URL_TEMPLATE
