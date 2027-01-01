from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.warlord.application.UntapDeckFormat import UntapDeckFormat
from plugins.warlord.infrastructure.WarlordCCGDBImageSearcher import WarlordCCGDBImageSearcher

GAME_NAME = 'warlord'

class WarlordDeckFormats(Enum):
    UNTAP = 'untap'

class WarlordPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = WarlordDeckFormats
    image_searcher_factory = WarlordCCGDBImageSearcher
    deck_formats = {
        WarlordDeckFormats.UNTAP: UntapDeckFormat,
    }
