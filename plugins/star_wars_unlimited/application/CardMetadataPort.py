from typing import Protocol
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard


class CardMetadataLike(Protocol):
    async def get_card_name_and_title(self, card: StarWarsUnlimitedCard) -> tuple[str, str] | None:
        ...
