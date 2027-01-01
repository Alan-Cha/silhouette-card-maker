from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardIdentity import card_id


@dataclass
class LotRCard(Card):
    card_code: str = ''
    image_url: str | None = None
    back_image_url: str | None = None

    @classmethod
    def from_provider(cls, *, card_code: str, name: str, image_url: str | None,
                      quantity: int, index: int, back_image_url: str | None = None,
                      scenario: bool = False):
        # RingsDB codes are durable printing identities. Hall of Beorn's slug
        # or title fallback may be reused for different artwork; qualify it
        # with the provider and the actual faces to avoid cache collisions.
        identifier = (card_id(card_code or name, 'hallofbeorn', card_code, image_url, back_image_url)
                      if scenario or not card_code else card_code)
        return cls.from_entry(id=identifier, name=name, quantity=quantity, index=index,
                              card_code=card_code, image_url=image_url,
                              back_image_url=back_image_url)
