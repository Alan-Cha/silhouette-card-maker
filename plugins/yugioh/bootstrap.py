from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.yugioh.application.YDKDeckFormat import YDKDeckFormat
from plugins.yugioh.application.YDKEDeckFormat import YDKEDeckFormat
from plugins.yugioh.infrastructure.YGOProDeckImageSearcher import YGOProDeckImageSearcher

GAME_NAME = 'yugioh'

class YugiohDeckFormats(Enum):
    YDK  = 'ydk'
    YDKE = 'ydke'


class YugiohPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = YugiohDeckFormats
    image_searcher_factory = YGOProDeckImageSearcher
    deck_formats = {
        YugiohDeckFormats.YDK: YDKDeckFormat,
        YugiohDeckFormats.YDKE: YDKEDeckFormat,
    }
