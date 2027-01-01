from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.star_wars_unlimited.infrastructure.MissingInformationSearcher import MissingInformationSearcher
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.star_wars_unlimited.application.MeleeDeckFormat import MeleeDeckFormat
from plugins.star_wars_unlimited.application.PicklistDeckFormat import PicklistDeckFormat
from plugins.star_wars_unlimited.application.SWUDBJSONDeckFormat import SWUDBJSONDeckFormat
from plugins.star_wars_unlimited.infrastructure.SWUDBImageSearcher import SWUDBImageSearcher

GAME_NAME = 'star_wars_unlimited'

class StarWarsUnlimitedDeckFormats(Enum):
    MELEE     = 'melee'
    PICKLIST  = 'picklist'
    SWUDBJSON = 'swudb_json'

class StarWarsUnlimitedPlugin(ConfiguredGamePlugin[StarWarsUnlimitedCard]):
    game_name = GAME_NAME
    deck_format_enum = StarWarsUnlimitedDeckFormats
    has_double_sided_cards = True
    image_searcher_factory = SWUDBImageSearcher
    deck_formats = {
        StarWarsUnlimitedDeckFormats.MELEE: MeleeDeckFormat,
        StarWarsUnlimitedDeckFormats.PICKLIST: PicklistDeckFormat,
        StarWarsUnlimitedDeckFormats.SWUDBJSON: bind_format(SWUDBJSONDeckFormat, metadata_searcher=MissingInformationSearcher),
    }
