from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.Deck import Deck
from plugins.mtg.application.RelatedCardResolverPort import RelatedCardResolverLike
from plugins.mtg.domain.MTGCard import MTGCard


class RelatedCards:
    def __init__(self, resolver: RelatedCardResolverLike):
        self.resolver = resolver

    async def __call__(self, deck: Deck[Card]) -> list[Card]:
        tokens: list[Card] = []
        for card in deck.cards:
            if not isinstance(card, MTGCard):
                continue
            try:
                tokens.extend(await self.resolver.related_tokens(card))
            except Exception as error:
                print(f'Warning: unable to resolve related tokens for {card.name}: {error}')
        return tokens
