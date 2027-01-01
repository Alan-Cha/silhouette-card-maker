from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.sorcery_contested_realm.infrastructure.CuriosaDeckSearcher import CuriosaDeckSearcher
from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.sorcery_contested_realm.infrastructure.CuriosaImageSearcher import CuriosaImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat

GAME_NAME = 'sorcery_contested_realm'

class SorceryDeckFormats(Enum):
    CURIOSA_URL = 'curiosa_url'

class SorceryPlugin(ConfiguredGamePlugin[SorceryCard]):
    game_name = GAME_NAME
    deck_format_enum = SorceryDeckFormats
    image_searcher_factory = CuriosaImageSearcher
    deck_formats = {
        SorceryDeckFormats.CURIOSA_URL: bind_format(URLDeckFormat, deck_searcher=CuriosaDeckSearcher),
    }
