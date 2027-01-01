from enum import Enum
from plugins.cyberpunk.infrastructure.CyberpunkPrintingSearcher import CyberpunkPrintingSearcher
from plugins.abstraction_base.bootstrap import bind_format
from plugins.cyberpunk.infrastructure.CyberpunkDeckSearcher import CyberpunkDeckSearcher
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.cyberpunk.application.LimitlessDeckFormat import LimitlessDeckFormat
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.cyberpunk.infrastructure.CyberpunkImageSearcher import CyberpunkImageSearcher

GAME_NAME = 'cyberpunk'

class CyberpunkDeckFormats(Enum):
    LIMITLESS = 'limitless'
    CYBERPUNKTCG_URL = 'cyberpunktcg_url'

class CyberpunkPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = CyberpunkDeckFormats
    image_searcher_factory = CyberpunkImageSearcher
    deck_formats = {
        CyberpunkDeckFormats.LIMITLESS: bind_format(LimitlessDeckFormat, printing_searcher=CyberpunkPrintingSearcher),
        CyberpunkDeckFormats.CYBERPUNKTCG_URL: bind_format(URLDeckFormat, deck_searcher=CyberpunkDeckSearcher),
    }
