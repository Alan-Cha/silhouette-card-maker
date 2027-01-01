from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card


@dataclass
class KeyForgeCard(Card):
    image_url: str | None = None
