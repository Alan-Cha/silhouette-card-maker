from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.ashes_reborn.infrastructure.AshesRebornDeckSearcher import AshesRebornDeckSearcher
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import MultiSourceGamePlugin
from plugins.ashes_reborn.infrastructure.AshesImageSearcher import AshesImageSearcher
from plugins.ashes_reborn.infrastructure.AshesDBImageSearcher import AshesDBImageSearcher
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.ashes_reborn.ImageServerSource import ImageServerSource

GAME_NAME = 'ashes_reborn'

class AshesRebornDeckFormats(Enum):
    ASHESDB_URL = 'ashesdb_share_url'
    ASHES_URL   = 'ashes_share_url'


class AshesRebornPlugin(MultiSourceGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = AshesRebornDeckFormats
    deck_formats = {
        AshesRebornDeckFormats.ASHESDB_URL: bind_format(URLDeckFormat, deck_searcher=AshesRebornDeckSearcher),
        AshesRebornDeckFormats.ASHES_URL: bind_format(URLDeckFormat, deck_searcher=AshesRebornDeckSearcher),
    }
    image_source_enum = ImageServerSource
    default_image_source = ImageServerSource.ASHES
    image_searcher_factories = {
        ImageServerSource.ASHES: AshesImageSearcher,
        ImageServerSource.ASHESDB: AshesDBImageSearcher,
    }
