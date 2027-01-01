from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.CachedImageRepository import CachedImageRepository
from plugins.abstraction_base.domain.CardIdentity import card_id
from plugins.mtg.domain.MPCFillCard import MPCFillCard


class MPCFillImageRepository(CachedImageRepository[MPCFillCard]):
    """Cache independent artwork IDs, but save using the physical card's paired ID."""

    def get_cache_identity(self, card: MPCFillCard, face: CardFace) -> tuple[str, CardFace] | None:
        source_id = card.artwork_id(face)
        if source_id:
            return card_id('artwork', 'mpcfill', source_id), CardFace.FRONT
        return None
