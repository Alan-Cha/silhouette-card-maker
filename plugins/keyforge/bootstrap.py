from enum import Enum

from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin, PROJECT_GAME_DIRECTORY, bind_format
from plugins.abstraction_base.infrastructure.CardImageExporter import named_placement_stem
from plugins.keyforge.application.ArchonArcanaDeckFormat import ArchonArcanaDeckFormat
from plugins.keyforge.domain.KeyForgeCard import KeyForgeCard
from plugins.keyforge.infrastructure.ArchonArcanaImageSearcher import ArchonArcanaImageSearcher, resolve_card
from plugins.keyforge.infrastructure.MasterVaultDeckSearcher import MasterVaultDeckSearcher

GAME_NAME = 'keyforge'


class KeyForgeDeckFormats(str, Enum):
    ARCHON_ARCANA = 'archon_arcana'
    MASTER_VAULT_URL = 'master_vault_url'
    DECKS_OF_KEYFORGE_URL = 'decks_of_keyforge_url'


class KeyForgePlugin(ConfiguredGamePlugin[KeyForgeCard]):
    game_name = GAME_NAME
    deck_format_enum = KeyForgeDeckFormats
    image_searcher_factory = ArchonArcanaImageSearcher
    continue_on_card_error = True
    card_resolver = staticmethod(resolve_card)
    output_path = PROJECT_GAME_DIRECTORY
    placement_stem = staticmethod(named_placement_stem)
    deck_formats = {
        KeyForgeDeckFormats.ARCHON_ARCANA: ArchonArcanaDeckFormat,
        KeyForgeDeckFormats.MASTER_VAULT_URL: bind_format(URLDeckFormat, deck_searcher=MasterVaultDeckSearcher),
        KeyForgeDeckFormats.DECKS_OF_KEYFORGE_URL: bind_format(URLDeckFormat, deck_searcher=MasterVaultDeckSearcher),
    }
