from enum import Enum
from plugins.pokemon.domain.PokemonCard import PokemonCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.pokemon.application.LimitlessDeckFormat import LimitlessDeckFormat
from plugins.pokemon.infrastructure.PokemonImageSearcher import PokemonImageSearcher

GAME_NAME = 'pokemon'

class PokemonDeckFormats(Enum):
    LIMITLESS = 'limitless'

class PokemonPlugin(ConfiguredGamePlugin[PokemonCard]):
    game_name = GAME_NAME
    deck_format_enum = PokemonDeckFormats
    image_searcher_factory = PokemonImageSearcher
    deck_formats = {
        PokemonDeckFormats.LIMITLESS: LimitlessDeckFormat,
    }
