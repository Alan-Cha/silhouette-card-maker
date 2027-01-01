from enum import Enum

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin, PROJECT_GAME_DIRECTORY, bind_format
from plugins.abstraction_base.infrastructure.CardImageExporter import named_placement_stem
from plugins.arkham_horror_lcg.application.ArkhamDBJSONDeckFormat import ArkhamDBJSONDeckFormat
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.arkham_horror_lcg.domain.ArkhamCard import ArkhamCard
from plugins.arkham_horror_lcg.infrastructure.ArkhamDBDeckSearcher import ArkhamDBDeckSearcher
from plugins.arkham_horror_lcg.infrastructure.ArkhamDBImageSearcher import ArkhamDBImageSearcher, resolve_card

GAME_NAME = 'arkham_horror_lcg'


class ArkhamHorrorDeckFormats(str, Enum):
    ARKHAMDB_JSON = 'arkhamdb_json'
    ARKHAMDB_URL = 'arkhamdb_url'


class ArkhamHorrorPlugin(ConfiguredGamePlugin[ArkhamCard]):
    game_name = GAME_NAME
    deck_format_enum = ArkhamHorrorDeckFormats
    image_searcher_factory = ArkhamDBImageSearcher
    has_double_sided_cards = True
    continue_on_card_error = True
    card_resolver = staticmethod(resolve_card)
    output_path = PROJECT_GAME_DIRECTORY
    placement_stem = staticmethod(named_placement_stem)
    deck_formats = {
        ArkhamHorrorDeckFormats.ARKHAMDB_JSON: ArkhamDBJSONDeckFormat,
        ArkhamHorrorDeckFormats.ARKHAMDB_URL: bind_format(URLDeckFormat, deck_searcher=ArkhamDBDeckSearcher, allow_multiple_urls=lambda: False),
    }
