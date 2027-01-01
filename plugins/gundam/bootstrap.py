from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.gundam.application.LimitlessDeckFormat import LimitlessDeckFormat
from plugins.gundam.application.DeckPlanetDeckFormat import DeckPlanetDeckFormat
from plugins.gundam.application.EgmanDeckFormat import EgmanDeckFormat
from plugins.gundam.application.ExBurstDeckFormat import ExBurstDeckFormat
from plugins.gundam.infrastructure.BandaiImageSearcher import BandaiImageSearcher

GAME_NAME = 'gundam'

class GundamDeckFormats(Enum):
    DECKPLANET = 'deckplanet'
    EGMAN      = 'egman'
    EXBURST    = 'exburst'
    LIMITLESS  = 'limitless'

class GundamPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = GundamDeckFormats
    image_searcher_factory = BandaiImageSearcher
    deck_formats = {
        GundamDeckFormats.DECKPLANET: DeckPlanetDeckFormat,
        GundamDeckFormats.EGMAN: EgmanDeckFormat,
        GundamDeckFormats.EXBURST: ExBurstDeckFormat,
        GundamDeckFormats.LIMITLESS: LimitlessDeckFormat,
    }
