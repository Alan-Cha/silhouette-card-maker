from enum import Enum
from plugins.riftbound.domain.RiftboundCard import RiftboundCard

from plugins.abstraction_base.bootstrap import MultiSourceGamePlugin
from plugins.riftbound.application.PiltoverArchiveDeckFormat import PiltoverArchiveDeckFormat
from plugins.riftbound.application.TTSDeckFormat import TTSDeckFormat
from plugins.riftbound.infrastructure.RiftManaImageSearcher import RiftManaImageSearcher
from plugins.riftbound.infrastructure.PiltoverArchiveImageSearcher import PiltoverArchiveImageSearcher
from plugins.riftbound.infrastructure.RiftManaCardSearcher import RiftManaCardSearcher
from plugins.riftbound.application.ResolveCardIdentities import ResolveCardIdentities
from plugins.riftbound.ImageServerSource import ImageServerSource

GAME_NAME = 'riftbound'

class RiftboundDeckFormats(Enum):
    PILTOVER_ARCHIVE   = 'piltover_archive'
    TABLETOP_SIMULATOR = 'tts'

class RiftboundPlugin(MultiSourceGamePlugin[RiftboundCard]):
    game_name = GAME_NAME
    deck_format_enum = RiftboundDeckFormats
    deck_formats = {
        RiftboundDeckFormats.PILTOVER_ARCHIVE: PiltoverArchiveDeckFormat,
        RiftboundDeckFormats.TABLETOP_SIMULATOR: TTSDeckFormat,
    }
    image_source_enum = ImageServerSource
    default_image_source = ImageServerSource.PILTOVER_ARCHIVE
    image_searcher_factories = {
        ImageServerSource.RIFTMANA: RiftManaImageSearcher,
        ImageServerSource.PILTOVER_ARCHIVE: PiltoverArchiveImageSearcher,
    }

    def __init__(self, format, image_server=None):
        super().__init__(format, image_server,
                         identity_resolver=ResolveCardIdentities(RiftManaCardSearcher()))
