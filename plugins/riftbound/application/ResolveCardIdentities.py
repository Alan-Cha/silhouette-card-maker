from plugins.abstraction_base.domain.Deck import Deck
from plugins.riftbound.application.CardNumberResolverPort import CardNumberResolverLike
from plugins.riftbound.domain.RiftboundCard import RiftboundCard


class ResolveCardIdentities:
    def __init__(self, searcher: CardNumberResolverLike):
        self.searcher = searcher

    async def __call__(self, deck: Deck[RiftboundCard]) -> Deck[RiftboundCard]:
        resolved: dict[str | int, str | None] = {}
        for card in deck.cards:
            if card.card_number is None:
                if card.id not in resolved:
                    resolved[card.id] = await self.searcher.get_card_number(card)
                card.resolve_number(resolved[card.id])
        return deck
