from enum import Enum
from plugins.flesh_and_blood.domain.FleshAndBloodCard import FleshAndBloodCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.flesh_and_blood.application.FabraryDeckFormat import FabraryDeckFormat
from plugins.flesh_and_blood.infrastructure.FleshAndBloodImageSearcher import FleshAndBloodImageSearcher

GAME_NAME = 'flesh_and_blood'

class FleshAndBloodDeckFormats(Enum):
    FABRARY = 'fabrary'

class FleshAndBloodPlugin(ConfiguredGamePlugin[FleshAndBloodCard]):
    game_name = GAME_NAME
    deck_format_enum = FleshAndBloodDeckFormats
    has_double_sided_cards = True
    image_searcher_factory = FleshAndBloodImageSearcher
    deck_formats = {
        FleshAndBloodDeckFormats.FABRARY: FabraryDeckFormat,
    }
