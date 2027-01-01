from enum import Enum
from plugins.lorcana.domain.LorcanaCard import LorcanaCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.lorcana.application.DreambornDeckFormat import DreambornDeckFormat
from plugins.lorcana.infrastructure.LorcastImageSearcher import LorcastImageSearcher

GAME_NAME = 'lorcana'

class LorcanaDeckFormats(Enum):
    DREAMBORN = 'dreamborn'

class LorcanaPlugin(ConfiguredGamePlugin[LorcanaCard]):
    game_name = GAME_NAME
    deck_format_enum = LorcanaDeckFormats
    image_searcher_factory = LorcastImageSearcher
    deck_formats = {
        LorcanaDeckFormats.DREAMBORN: DreambornDeckFormat,
    }
