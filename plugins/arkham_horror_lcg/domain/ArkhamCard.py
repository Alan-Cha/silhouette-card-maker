from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card


@dataclass
class ArkhamCard(Card):
    image_url: str | None = None
    back_image_url: str | None = None
    double_sided: bool = False
