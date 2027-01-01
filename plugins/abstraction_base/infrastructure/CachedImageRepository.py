from pathlib import Path
from asyncio import gather
from collections.abc import Sequence

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.application.ImageRepositoryPort import ImageRepositoryLike
from plugins.abstraction_base.infrastructure.ImageCachePort import ImageCacheLike
from plugins.abstraction_base.infrastructure.ImageSearcherPort import ImageSearcherLike
from plugins.abstraction_base.infrastructure.ImageManipulation import InvalidImageData, normalize_card_image
from plugins.abstraction_base.infrastructure.CardImageExporter import PlacementStem, export_card_images, plan_placement_stems


class CachedImageRepository(ImageRepositoryLike[C]):
    def __init__(self, cache: ImageCacheLike, searcher: ImageSearcherLike[C],
                 output_path: str | Path = 'game', *, placement_stem: PlacementStem | None = None):
        self._cache = cache
        self._searcher = searcher
        self.output_path = Path(output_path)
        self.placement_stem = placement_stem

    def get_cache_identity(self, card: C, face: CardFace) -> tuple[str | int, CardFace] | None:
        """Separate artwork identity from the physical card output identity."""
        return card.id, face

    async def get_image(self, card: C, face: CardFace = CardFace.FRONT) -> CardImage | None:
        identity = self.get_cache_identity(card, face)
        if identity is None:
            return None
        cache_id, cache_face = identity
        image = await self._cache.get_cached_image(cache_id, cache_face)
        if image is not None:
            try:
                return await normalize_card_image(card.id, image)
            except InvalidImageData:
                pass
        found = await self._searcher.find_image_data(card, face)
        if found is None or found == b'':
            return None
        image = await normalize_card_image(cache_id, found)
        await self._cache.save_cached_image(cache_id, image, cache_face)
        return await normalize_card_image(card.id, image)

    async def save_image(self, card: C) -> None:
        await export_card_images(card, Path(self.output_path), placement_stem=self.placement_stem)

    async def save_images(self, cards: Sequence[C]) -> list[BaseException | None]:
        """Plan all names before concurrent writes; report failures in input order."""
        plan = plan_placement_stems(cards, self.placement_stem)
        return await gather(*(export_card_images(card, Path(self.output_path), stems=stems)
                              for card, stems in zip(cards, plan)), return_exceptions=True)
