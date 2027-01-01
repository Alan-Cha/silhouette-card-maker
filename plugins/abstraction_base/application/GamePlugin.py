from __future__ import annotations

from asyncio import gather
from collections.abc import Awaitable, Callable
from contextlib import AbstractAsyncContextManager, nullcontext
from pathlib import Path

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.application.GamePluginPort import GamePluginLike
from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.application.DecklistReaderPort import DecklistReaderLike
from plugins.abstraction_base.application.ImageRepositoryPort import ImageRepositoryLike

ExecutionScope = Callable[[], AbstractAsyncContextManager[None]]


class GamePlugin(GamePluginLike[C]):
    """Deck-processing use case; dependencies are supplied by the composition root."""

    def __init__(
        self,
        deck_parser: DeckFormatLike[C],
        image_repository: ImageRepositoryLike[C],
        decklist_reader: DecklistReaderLike,
        *,
        execution_scope: ExecutionScope = nullcontext,
        has_double_sided_cards: bool = False,
        identity_resolver: Callable[[Deck[C]], Awaitable[Deck[C]]] | None = None,
        related_cards: Callable[[Deck[C]], Awaitable[list[C]]] | None = None,
    ):
        if not callable(getattr(deck_parser, 'parse_decklist', None)) or not isinstance(getattr(deck_parser, 'accepts_inline', None), bool):
            raise TypeError('GamePlugin requires a deck format with an inline capability')
        if not all(callable(getattr(image_repository, name, None)) for name in ('get_image', 'save_image')):
            raise TypeError('GamePlugin requires an image repository')
        if not callable(decklist_reader) or not callable(execution_scope):
            raise TypeError('GamePlugin requires a reader and an execution scope')
        self.format = deck_parser
        self.image_repository = image_repository
        self.read_decklist = decklist_reader
        self.execution_scope = execution_scope
        self.has_double_sided_cards = has_double_sided_cards
        self.identity_resolver = identity_resolver
        self.related_cards = related_cards

    @property
    def is_inline_format(self) -> bool:
        return self.format.accepts_inline

    async def resolve_card_identities(self, deck: Deck[C]) -> Deck[C]:
        return await self.identity_resolver(deck) if self.identity_resolver is not None else deck

    async def get_related_cards(self, deck: Deck[C]) -> list[C]:
        return await self.related_cards(deck) if self.related_cards is not None else []

    async def prepare_deck(self, decklist: str | Path) -> Deck[C]:
        async with self.execution_scope():
            text = self.read_decklist(decklist, allow_inline=self.is_inline_format)
            original = await self.format.parse_decklist(text)
            resolved = await self.resolve_card_identities(original)
            deck = resolved.deduplicated()
            additions = await self.get_related_cards(deck)
            if additions:
                deck = Deck(cards=[*deck.cards, *additions]).deduplicated()
            return deck

    async def parse_deck(self, decklist: str | Path) -> Deck[C]:
        async with self.execution_scope():
            return await self.get_card_images_for_deck(await self.prepare_deck(decklist))

    async def get_card_images_for_deck(self, deck: Deck[C]) -> Deck[C]:
        for card in deck.cards:
            card.front_image = await self.image_repository.get_image(card, CardFace.FRONT)
            if self.has_double_sided_cards:
                card.back_image = await self.image_repository.get_image(card, CardFace.BACK)
        return deck

    async def save_deck(self, deck: Deck[C]) -> None:
        await gather(*(self.image_repository.save_image(card) for card in deck.cards))

    async def run(self, decklist: str | Path) -> None:
        async with self.execution_scope():
            await self.save_deck(await self.parse_deck(decklist))
