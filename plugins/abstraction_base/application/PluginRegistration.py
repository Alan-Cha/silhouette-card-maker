from enum import Enum
from typing import Any, Protocol

from plugins.abstraction_base.application.GamePluginPort import GamePluginLike


class PluginRegistrationLike(Protocol):
    @property
    def deck_format_enum(self) -> type[Enum] | None:
        ...

    @property
    def image_source_enum(self) -> type[Enum] | None:
        ...

    @property
    def default_image_source(self) -> Enum | None:
        ...

    def supports_inline(self, format: Enum | str) -> bool:
        ...

    def __call__(self, format: Enum | str, *args: Any, **kwargs: Any) -> GamePluginLike[Any]:
        ...
