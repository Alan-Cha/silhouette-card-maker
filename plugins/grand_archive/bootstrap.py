from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.grand_archive.application.OmnideckDeckFormat import OmnideckDeckFormat
from plugins.grand_archive.infrastructure.GrandArchiveImageSearcher import GrandArchiveImageSearcher

GAME_NAME = 'grand_archive'

class GrandArchiveDeckFormats(Enum):
    OMNIDECK = 'omnideck'

class GrandArchivePlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = GrandArchiveDeckFormats
    image_searcher_factory = GrandArchiveImageSearcher
    deck_formats = {
        GrandArchiveDeckFormats.OMNIDECK: OmnideckDeckFormat,
    }
