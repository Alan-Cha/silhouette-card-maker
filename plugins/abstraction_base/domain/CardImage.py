from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class CardImage:
    filename: str
    data: bytes

    # Only byte-inferred images carry trusted metadata. Direct construction
    # and dataclasses.replace() remain supported and are normalized on entry.
    _canonical: ClassVar[bool] = False

    @property
    def is_canonical(self) -> bool:
        return self._canonical

    @classmethod
    def _from_inferred_name(cls, filename: str, data: bytes) -> CardImage:
        image = cls(filename, data)
        object.__setattr__(image, '_canonical', True)
        return image
