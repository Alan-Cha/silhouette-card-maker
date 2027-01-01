"""Shared image-file operations for the cache and output repository."""
from contextlib import contextmanager
from glob import escape
from hashlib import sha256
from re import fullmatch
from pathlib import Path
from tempfile import NamedTemporaryFile, gettempdir
from unicodedata import normalize
import os

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.CardIdentity import canonical_card_id
from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.StringManipulation import clean_file_name


def portable_file_key(stem: str) -> str:
    return normalize('NFC', stem).casefold().rstrip(' .')


@contextmanager
def image_file_lock(key: Path):
    """Serialize a storage key across threads and cooperating local processes.

    Lock files live outside artwork directories and are never unlinked while
    a process could still hold their handles.
    """
    identity = portable_file_key(str(key.resolve()))
    digest = sha256(identity.encode('utf-8')).hexdigest()
    directory = Path(gettempdir()) / 'scm-image-locks'
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / digest).open('a+b') as handle:
        if os.name == 'nt':
            import msvcrt
            import errno
            from time import sleep
            handle.seek(0, os.SEEK_END)
            if handle.tell() == 0:
                handle.write(b'\0')
                handle.flush()
            while True:
                handle.seek(0)
                try:
                    msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
                    break
                except OSError as error:
                    if error.errno not in (errno.EACCES, errno.EAGAIN, errno.EDEADLK):
                        raise
                    sleep(0.025)
            try:
                yield
            finally:
                handle.seek(0)
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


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


def remove_stale_image_files_locked(path: Path) -> None:
    """Remove obsolete extensions while the caller holds the stem lock."""
    for stale in matching_image_files(path.parent, path.stem):
        if stale != path:
            stale.unlink(missing_ok=True)


def atomic_write_file(path: Path, data: bytes) -> None:
    """Replace the destination atomically without removing neighboring files."""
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

def write_image_file_locked(path: Path, data: bytes) -> None:
    """Caller holds the storage-key lock for the entire transaction."""
    atomic_write_file(path, data)
    remove_stale_image_files_locked(path)


def write_image_file(path: Path, data: bytes) -> None:
    with image_file_lock(path.parent / path.stem):
        write_image_file_locked(path, data)


def write_placement_images(directory: Path, stems: list[str], image: CardImage) -> None:
    """Write one face's preallocated physical copies in a filesystem worker."""
    extension = Path(image.filename).suffix
    for stem in stems:
        write_image_file(directory / f'{stem}{extension}', image.data)
