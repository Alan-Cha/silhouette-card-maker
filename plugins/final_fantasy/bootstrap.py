from enum import Enum
from plugins.final_fantasy.domain.FinalFantasyCard import FinalFantasyCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.final_fantasy.application.OCTGNDeckFormat import OCTGNDeckFormat
from plugins.final_fantasy.application.UntapDeckFormat import UntapDeckFormat
from plugins.final_fantasy.infrastructure.FinalFantasyImageSearcher import FinalFantasyImageSearcher

GAME_NAME = 'final_fantasy'

class FinalFantasyDeckFormats(Enum):
    OCTGN              = 'octgn_xml'
    TABLETOP_SIMULATOR = 'tts'
    UNTAP              = 'untap'


class FinalFantasyPlugin(ConfiguredGamePlugin[FinalFantasyCard]):
    game_name = GAME_NAME
    deck_format_enum = FinalFantasyDeckFormats
    image_searcher_factory = FinalFantasyImageSearcher
    deck_formats = {
        FinalFantasyDeckFormats.OCTGN: OCTGNDeckFormat,
        FinalFantasyDeckFormats.TABLETOP_SIMULATOR: UntapDeckFormat,
        FinalFantasyDeckFormats.UNTAP: UntapDeckFormat,
    }
