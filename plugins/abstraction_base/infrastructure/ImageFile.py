"""Shared image-file operations for the cache and output repository."""
from glob import escape
from hashlib import sha256
from re import fullmatch
from pathlib import Path
from tempfile import NamedTemporaryFile

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardIdentity import canonical_card_id
from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.StringManipulation import clean_file_name


def get_face_directory(root: Path, face: CardFace) -> Path:
    return root / ('double_sided' if face == CardFace.BACK else 'front')


def image_file_stem(card_id: str | int) -> str:
    """Safe storage identity; distinct IDs do not collapse after cleaning."""
    original = canonical_card_id(card_id)
    stem = clean_file_name(original)
    # Windows also reserves device names, even when followed by extensions.
    reserved = fullmatch(r'CON|PRN|AUX|NUL|COM[1-9¹²³]|LPT[1-9¹²³]',
                         stem.split('.')[0].rstrip(' ').upper())
    if stem != original or reserved or not stem.strip('. '):
        digest = sha256(original.encode('utf-8')).hexdigest()[:24]
        stem = f'{stem.strip(". ") or "card"}_{digest}'
        if reserved:
            stem = f'card_{stem}'
    return stem


def matching_image_files(directory: Path, stem: str) -> list[Path]:
    # The cache and output directories contain image files. Match the exact
    # stem regardless of extension, including literal dots and glob characters.
    paths = [
        path for path in directory.glob(f'{escape(stem)}.*')
        if path.stem == stem and path.is_file()
    ]
    extensionless = directory / stem
    if extensionless.stem == stem and extensionless.is_file():
        paths.append(extensionless)
    return paths


def remove_stale_image_files(path: Path) -> None:
    for stale in matching_image_files(path.parent, path.stem):
        if stale != path:
            stale.unlink(missing_ok=True)


def write_image_file(path: Path, data: bytes) -> None:
    """Replace the destination atomically, then remove obsolete extensions."""
    if not path.parent.is_dir():
        path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix='.image-', suffix='.tmp', delete=False) as file:
            temporary_path = Path(file.name)
            file.write(data)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    # Only delete stale variants after the new image was written successfully.
    remove_stale_image_files(path)


def write_placement_images(directory: Path, placements: list[int], image: CardImage) -> None:
    """Write one face's physical copies in a single filesystem worker."""
    for index, placement in enumerate(placements):
        write_image_file(directory / f'{placement}_{index}_{image.filename}', image.data)
