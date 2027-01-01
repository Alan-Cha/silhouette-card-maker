from enum import Enum
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.neuroscape.application.DeckPlanetDeckFormat import DeckPlanetDeckFormat
from plugins.neuroscape.application.DeckscapeDeckFormat import DeckscapeDeckFormat
from plugins.neuroscape.infrastructure.NeuroscapeImageSearcher import NeuroscapeImageSearcher

GAME_NAME = 'neuroscape'

class NeuroscapeDeckFormats(Enum):
    DECKPLANET = 'deckplanet'
    DECKSCAPE  = 'deckscape'

class NeuroscapePlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = NeuroscapeDeckFormats
    image_searcher_factory = NeuroscapeImageSearcher
    deck_formats = {
        NeuroscapeDeckFormats.DECKPLANET: DeckPlanetDeckFormat,
        NeuroscapeDeckFormats.DECKSCAPE: DeckscapeDeckFormat,
    }
