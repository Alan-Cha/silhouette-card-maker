from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.sorcery_contested_realm.infrastructure.SorceryDeckSearcher import SorceryDeckSearcher
from plugins.sorcery_contested_realm.domain.SorceryCard import SorceryCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.sorcery_contested_realm.infrastructure.SorceryImageSearcher import SorceryImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat

GAME_NAME = 'sorcery_contested_realm'

class SorceryDeckFormats(Enum):
    SORCERYTCG_URL = 'sorcerytcg_url'

class SorceryPlugin(ConfiguredGamePlugin[SorceryCard]):
    game_name = GAME_NAME
    deck_format_enum = SorceryDeckFormats
    image_searcher_factory = SorceryImageSearcher
    deck_formats = {
        SorceryDeckFormats.SORCERYTCG_URL: bind_format(URLDeckFormat, deck_searcher=SorceryDeckSearcher),
    }
