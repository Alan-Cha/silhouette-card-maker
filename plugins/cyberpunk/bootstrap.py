from enum import Enum

from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin, bind_format
from plugins.abstraction_base.domain.Card import Card
from plugins.cyberpunk.application.NameDeckFormat import NameDeckFormat
from plugins.cyberpunk.infrastructure.CyberpunkDeckSearcher import CyberpunkDeckSearcher
from plugins.cyberpunk.infrastructure.CyberpunkImageSearcher import CyberpunkImageSearcher
from plugins.cyberpunk.infrastructure.CyberpunkPrintingSearcher import CyberpunkPrintingSearcher

GAME_NAME = 'cyberpunk'
NAME_DECK_FORMAT = bind_format(NameDeckFormat, printing_resolver=CyberpunkPrintingSearcher)


class CyberpunkDeckFormats(Enum):
    CYBERPUNKTCG_URL = 'cyberpunktcg_url'
    MELEE = 'melee'
    TEXT = 'text'


class CyberpunkPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = CyberpunkDeckFormats
    image_searcher_factory = CyberpunkImageSearcher
    deck_formats = {
        CyberpunkDeckFormats.CYBERPUNKTCG_URL: bind_format(URLDeckFormat, deck_searcher=CyberpunkDeckSearcher),
        CyberpunkDeckFormats.MELEE: NAME_DECK_FORMAT,
        CyberpunkDeckFormats.TEXT: NAME_DECK_FORMAT,
    }
