from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.bushiroad.infrastructure.BushiroadDeckSearcher import BushiroadDeckSearcher
from plugins.bushiroad.domain.BushiroadCard import BushiroadCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.bushiroad.infrastructure.BushiroadImageSearcher import BushiroadImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat

GAME_NAME = 'bushiroad'

class BushiroadDeckFormats(Enum):
    BUSHIROAD_URL = 'bushiroad_url'

class BushiroadPlugin(ConfiguredGamePlugin[BushiroadCard]):
    game_name = GAME_NAME
    deck_format_enum = BushiroadDeckFormats
    has_double_sided_cards = True
    image_searcher_factory = BushiroadImageSearcher
    deck_formats = {
        BushiroadDeckFormats.BUSHIROAD_URL: bind_format(URLDeckFormat, deck_searcher=BushiroadDeckSearcher),
    }
