from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.one_piece.application.EgmanDeckFormat import EgmanDeckFormat
from plugins.one_piece.application.OPTCGSimDeckFormat import OPTCGSimDeckFormat
from plugins.one_piece.infrastructure.BandaiImageSearcher import BandaiImageSearcher

GAME_NAME = 'one_piece'

class OnePieceDeckFormats(Enum):
    EGMAN    = 'egman'
    OPTCGSIM = 'optcgsim'

class OnePiecePlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = OnePieceDeckFormats
    image_searcher_factory = BandaiImageSearcher
    deck_formats = {
        OnePieceDeckFormats.EGMAN: EgmanDeckFormat,
        OnePieceDeckFormats.OPTCGSIM: OPTCGSimDeckFormat,
    }
