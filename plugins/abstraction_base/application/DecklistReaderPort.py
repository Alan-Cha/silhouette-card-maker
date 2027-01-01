from pathlib import Path
from typing import Protocol


class DecklistReaderLike(Protocol):
    """An input reader; source resolution is not a domain responsibility."""

    def __call__(self, source: str | Path, *, allow_inline: bool = False) -> str:
        ...
