from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher

COOKIE_RUN_IMAGE_URL_TEMPLATE = 'https://storage.googleapis.com/cardeio-images/cookie-run-braverse/cards/small/{card_id}.png'
OLD_COOKIE_RUN_IMAGE_URL_TEMPLATE = 'https://storage.googleapis.com/cardeio-images/cookie-run-braverse/cards/small/{card_id}.webp'

class CookieRunImageSearcher(DirectImageSearcher[C]):
    url_template = COOKIE_RUN_IMAGE_URL_TEMPLATE
    fallback_url_template = OLD_COOKIE_RUN_IMAGE_URL_TEMPLATE
