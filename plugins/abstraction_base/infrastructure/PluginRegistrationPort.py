from enum import Enum
from typing import Any, Protocol

from plugins.abstraction_base.application.GamePluginPort import GamePluginLike


class PluginRegistrationLike(Protocol):
    """CLI registration; format values belong to the game's declared enum.

    The CLI passes a member of deck_format_enum (or its string value), not
    members of unrelated enums. Game-specific constructor options may vary.
    """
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
