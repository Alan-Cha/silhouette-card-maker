from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.chrono_core.infrastructure.ChronoCoreDeckSearcher import ChronoCoreDeckSearcher
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.chrono_core.infrastructure.ChronoCoreImageSearcher import ChronoCoreImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.chrono_core.application.TextDeckFormat import TextDeckFormat
from plugins.chrono_core.application.JSONDeckFormat import JSONDeckFormat

GAME_NAME = 'chrono_core'

class ChronoCoreDeckFormats(Enum):
    SLEEVED_URL = 'sleeved_url'
    TEXT        = 'text'
    JSON        = 'json'

class ChronoCorePlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = ChronoCoreDeckFormats
    image_searcher_factory = ChronoCoreImageSearcher
    deck_formats = {
        ChronoCoreDeckFormats.SLEEVED_URL: bind_format(URLDeckFormat, deck_searcher=ChronoCoreDeckSearcher),
        ChronoCoreDeckFormats.TEXT: TextDeckFormat,
        ChronoCoreDeckFormats.JSON: JSONDeckFormat,
    }
