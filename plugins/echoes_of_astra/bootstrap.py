from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.echoes_of_astra.application.TTSDeckFormat import TTSDeckFormat
from plugins.echoes_of_astra.application.TextDeckFormat import TextDeckFormat
from plugins.echoes_of_astra.infrastructure.EchoesOfAstraImageSearcher import EchoesOfAstraImageSearcher

GAME_NAME = 'echoes_of_astra'

class EchoesOfAstraDeckFormats(Enum):
    TABLETOP_SIMULATOR = 'tts'
    TEXT               = 'text'

class EchoesOfAstraPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = EchoesOfAstraDeckFormats
    image_searcher_factory = EchoesOfAstraImageSearcher
    deck_formats = {
        EchoesOfAstraDeckFormats.TABLETOP_SIMULATOR: TTSDeckFormat,
        EchoesOfAstraDeckFormats.TEXT: TextDeckFormat,
    }
