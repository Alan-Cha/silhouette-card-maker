from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.elestrals.application.EDKDeckFormat import EDKDeckFormat
from plugins.elestrals.infrastructure.ElestralsImageSearcher import ElestralsImageSearcher

GAME_NAME = 'elestrals'

class ElestralsDeckFormats(Enum):
    EDK = 'edk'

class ElestralsPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = ElestralsDeckFormats
    image_searcher_factory = ElestralsImageSearcher
    deck_formats = {
        ElestralsDeckFormats.EDK: EDKDeckFormat,
    }
