from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.cookie_run_braverse.infrastructure.CookieRunDeckSearcher import CookieRunDeckSearcher
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.cookie_run_braverse.infrastructure.CookieRunImageSearcher import CookieRunImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat

GAME_NAME = 'cookie_run_braverse'

class CookieRunDeckFormats(Enum):
    COOKIERUNTCG_URL = 'cookieruntcg_url'

class CookieRunPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = CookieRunDeckFormats
    image_searcher_factory = CookieRunImageSearcher
    deck_formats = {
        CookieRunDeckFormats.COOKIERUNTCG_URL: bind_format(URLDeckFormat, deck_searcher=CookieRunDeckSearcher),
    }
