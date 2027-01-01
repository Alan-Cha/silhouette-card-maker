from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.altered.application.AjordatDeckFormat import AjordatDeckFormat
from plugins.altered.infrastructure.AlteredImageSearcher import AlteredImageSearcher

GAME_NAME = 'altered'

class AlteredDeckFormats(Enum):
    AJORDAT = 'ajordat'

class AlteredPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = AlteredDeckFormats
    image_searcher_factory = AlteredImageSearcher
    deck_formats = {
        AlteredDeckFormats.AJORDAT: AjordatDeckFormat,
    }
