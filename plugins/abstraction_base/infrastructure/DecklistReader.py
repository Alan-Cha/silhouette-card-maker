from codecs import BOM_UTF16_LE, BOM_UTF16_BE
from pathlib import Path
from re import match


def resolve_decklist_source(source: str | Path, *, allow_inline: bool = False) -> str | Path:
    """Return a Path for file sources, or the untouched inline text."""
    if isinstance(source, Path) or not allow_inline:
        return Path(source)
    text = str(source)
    # Long/quoted YDKE and other URI schemes must never hit the filesystem.
    if match(r"^[\"']?[A-Za-z][A-Za-z0-9+.-]*://", text.lstrip()):
        return text
    try:
        path = Path(text)
        if path.exists():
            return path
    except OSError:
        pass
    return text


def validate_decklist_source(source: str | Path, *, allow_inline: bool = False) -> bool:
    resolved = resolve_decklist_source(source, allow_inline=allow_inline)
    try:
        return not isinstance(resolved, Path) or resolved.is_file()
    except OSError:
        return False


def read_decklist(source: str | Path, *, allow_inline: bool = False) -> str:
    """Read once, accepting BOM-marked UTF-16 or UTF-8 (with/without BOM).

    Inline input is returned untouched. File input uses universal newlines,
    as the old text-mode reader did. NULs and invalid Unicode are rejected.
    """
    path = resolve_decklist_source(source, allow_inline=allow_inline)
    if isinstance(path, str):
        return path
    data = path.read_bytes()
    is_utf16 = data.startswith((BOM_UTF16_LE, BOM_UTF16_BE))
    encoding_name = 'UTF-16' if is_utf16 else 'UTF-8'
    try:
        text = data.decode('utf-16' if is_utf16 else 'utf-8-sig')
    except UnicodeDecodeError as error:
        raise ValueError(f'{path} is not a valid {encoding_name} text file ({error}). Save the decklist as UTF-8 and try again.') from error
    if '\0' in text:
        raise ValueError(f'{path} contains NUL characters, so it is not a UTF-8 text file. Save the decklist as UTF-8 and try again.')
    return text.replace('\r\n', '\n').replace('\r', '\n')
