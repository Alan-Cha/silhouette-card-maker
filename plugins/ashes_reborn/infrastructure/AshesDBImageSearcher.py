from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

ASHESDB_IMAGE_URL_TEMPLATE = 'https://ashesdb-media.plaidhatgames.com/images/new-cards/{card_id}.jpg'

class AshesDBImageSearcher(DirectImageSearcher[C]):
    url_template = ASHESDB_IMAGE_URL_TEMPLATE
