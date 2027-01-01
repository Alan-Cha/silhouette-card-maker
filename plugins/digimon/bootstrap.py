from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.digimon.application.DigimonCardAppDeckFormat import DigimonCardAppDeckFormat
from plugins.digimon.application.DigimonCardDevDeckFormat import DigimonCardDevDeckFormat
from plugins.digimon.application.DigimonMetaDeckFormat import DigimonMetaDeckFormat
from plugins.digimon.application.TTSDeckFormat import TTSDeckFormat
from plugins.digimon.application.UntapDeckFormat import UntapDeckFormat
from plugins.digimon.infrastructure.BandaiImageSearcher import BandaiImageSearcher

GAME_NAME = 'digimon'

class DigimonDeckFormats(Enum):
    DIGIMONCARDAPP     = 'digimoncardapp'
    DIGIMONCARDDEV     = 'digimoncarddev'
    DIGIMONCARDIO      = 'digimoncardio'
    DIGIMONMETA        = 'digimonmeta'
    TABLETOP_SIMULATOR = 'tts'
    UNTAP              = 'untap'

class DigimonPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = DigimonDeckFormats
    image_searcher_factory = BandaiImageSearcher
    deck_formats = {
        DigimonDeckFormats.DIGIMONCARDAPP: DigimonCardAppDeckFormat,
        DigimonDeckFormats.DIGIMONCARDDEV: DigimonCardDevDeckFormat,
        DigimonDeckFormats.DIGIMONCARDIO: DigimonCardDevDeckFormat,
        DigimonDeckFormats.DIGIMONMETA: DigimonMetaDeckFormat,
        DigimonDeckFormats.TABLETOP_SIMULATOR: TTSDeckFormat,
        DigimonDeckFormats.UNTAP: UntapDeckFormat,
    }
