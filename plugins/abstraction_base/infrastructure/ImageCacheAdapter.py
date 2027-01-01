from asyncio import to_thread
from pathlib import Path

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.ImageCachePort import ImageCacheLike
from plugins.abstraction_base.infrastructure.ImageManipulation import normalize_card_image
from plugins.abstraction_base.infrastructure.ImageFile import (
    get_face_directory, image_file_stem, matching_image_files, remove_stale_image_files, write_image_file,
)


class ImageCacheAdapter(ImageCacheLike):
    def __init__(self, game: str):
        self.game = game
        self.cache_path = Path('.cache') / 'images' / game

    def face_directory(self, face: CardFace) -> Path:
        return get_face_directory(self.cache_path, face)

    def _find_cached_path(self, card_id: str | int, face: CardFace) -> Path | None:
        try:
            paths = matching_image_files(self.face_directory(face), image_file_stem(card_id))
            return max(paths, key=lambda p: (p.stat().st_mtime_ns, p.name), default=None)
        except FileNotFoundError:
            return None

    async def get_cached_image(self, card_id: str | int, face: CardFace = CardFace.FRONT) -> CardImage | None:
        cached_path = await to_thread(self._find_cached_path, card_id, face)
        if cached_path is None:
            return None
        try:
            data = await to_thread(cached_path.read_bytes)
        except FileNotFoundError:
            return None

        # A disk hit is an ingress boundary: repair old/mislabeled extensions.
        image = await normalize_card_image(card_id, data)
        canonical_path = self.face_directory(face) / image.filename
        if canonical_path != cached_path:
            await to_thread(write_image_file, canonical_path, image.data)
        else:
            await to_thread(remove_stale_image_files, canonical_path)
        return image

    async def save_cached_image(self, card_id: str | int, image: CardImage | bytes,
                                face: CardFace = CardFace.FRONT) -> None:
        if not isinstance(image, (CardImage, bytes)):
            raise TypeError('Cache writes require a CardImage or bytes')
        normalized = await normalize_card_image(card_id, image)
        await to_thread(write_image_file, self.face_directory(face) / normalized.filename, normalized.data)
