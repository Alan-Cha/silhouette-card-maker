from asyncio import to_thread
from hashlib import sha256
from json import dumps, loads
from pathlib import Path

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardIdentity import canonical_card_id
from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.ImageCachePort import ImageCacheLike
from plugins.abstraction_base.infrastructure.ImageManipulation import InvalidImageData, create_card_image_sync, normalize_card_image
from plugins.abstraction_base.infrastructure.ImageFile import (
    atomic_write_file, get_face_directory, image_file_lock, image_file_stem,
    matching_image_files, portable_file_key, remove_stale_image_files_locked, write_image_file_locked,
)


class ImageCacheAdapter(ImageCacheLike):
    def __init__(self, game: str):
        self.game = game
        self.cache_path = Path('.cache') / 'images' / game

    def face_directory(self, face: CardFace) -> Path:
        return get_face_directory(self.cache_path, face)

    def _storage_stem(self, card_id: str | int, directory: Path, *, writing: bool) -> str | None:
        """Claim old stems lazily; allocate a separate stem for known collisions.

        Ownership records are outside image directories. Old untracked images
        are reused by exact historical stem, never by a case-insensitive guess.
        """
        identifier = canonical_card_id(card_id)
        base = image_file_stem(card_id)
        digest = sha256(identifier.encode('utf-8')).hexdigest()[:24]
        owners = self.cache_path / '.identities' / directory.name
        with image_file_lock(owners):
            identity_file = owners / 'by-id' / (sha256(identifier.encode('utf-8')).hexdigest() + '.json')
            if identity_file.exists():
                identity = loads(identity_file.read_text(encoding='utf-8'))
                stem = identity['stem']
                owner_file = owners / (sha256(portable_file_key(stem).encode('utf-8')).hexdigest() + '.json')
                if (identity['id'] != identifier or not owner_file.is_file()
                        or loads(owner_file.read_text(encoding='utf-8')) != identity):
                    raise ValueError('Cache identity record does not match its storage owner')
                return stem

            def record(stem: str, owner_file: Path) -> str:
                data = dumps({'id': identifier, 'stem': stem}, ensure_ascii=False).encode('utf-8')
                atomic_write_file(owner_file, data)
                atomic_write_file(identity_file, data)
                return stem

            attempt = 0
            while True:
                stem = base if attempt == 0 else f'{base}__{digest}' + (f'_{attempt}' if attempt > 1 else '')
                key = portable_file_key(stem)
                owner_file = owners / (sha256(key.encode('utf-8')).hexdigest() + '.json')
                if owner_file.exists():
                    owner = loads(owner_file.read_text(encoding='utf-8'))
                    if owner['id'] == identifier:
                        return record(owner['stem'], owner_file)
                    attempt += 1
                    continue

                exact = matching_image_files(directory, stem)
                # Do not claim a differently cased / normalized legacy path
                # or an untracked suffix that might belong to another card.
                portable_conflict = directory.is_dir() and any(
                    path.is_file() and portable_file_key(path.stem) == key
                    and path.stem != stem for path in directory.iterdir()
                )
                if portable_conflict or (attempt and exact):
                    attempt += 1
                    continue
                if not writing and not exact:
                    return None
                return record(stem, owner_file)

    @staticmethod
    def _cached_paths(directory: Path, stem: str) -> list[Path]:
        candidates = []
        for path in matching_image_files(directory, stem):
            try:
                candidates.append((path.stat().st_mtime_ns, path.name, path))
            except FileNotFoundError:
                continue
        return [path for _, _, path in sorted(candidates, reverse=True)]

    def _read(self, card_id: str | int, face: CardFace) -> CardImage | None:
        directory = self.face_directory(face)
        stem = self._storage_stem(card_id, directory, writing=False)
        if stem is None:
            return None
        with image_file_lock(directory / stem):
            for cached_path in self._cached_paths(directory, stem):
                try:
                    image = create_card_image_sync(card_id, cached_path.read_bytes())
                except (FileNotFoundError, InvalidImageData):
                    continue
                canonical_path = directory / (stem + Path(image.filename).suffix)
                if canonical_path != cached_path:
                    write_image_file_locked(canonical_path, image.data)
                else:
                    remove_stale_image_files_locked(canonical_path)
                # Report the logical artwork filename, not its disambiguated
                # physical cache-storage location.
                return image
        return None

    async def get_cached_image(self, card_id: str | int, face: CardFace = CardFace.FRONT) -> CardImage | None:
        return await to_thread(self._read, card_id, face)

    def _write(self, card_id: str | int, image: CardImage, face: CardFace) -> None:
        directory = self.face_directory(face)
        stem = self._storage_stem(card_id, directory, writing=True)
        assert stem is not None
        with image_file_lock(directory / stem):
            write_image_file_locked(directory / (stem + Path(image.filename).suffix), image.data)

    async def save_cached_image(self, card_id: str | int, image: CardImage | bytes,
                                face: CardFace = CardFace.FRONT) -> None:
        if not isinstance(image, (CardImage, bytes)):
            raise TypeError('Cache writes require a CardImage or bytes')
        normalized = await normalize_card_image(card_id, image)
        await to_thread(self._write, card_id, normalized, face)
