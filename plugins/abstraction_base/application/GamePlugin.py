from __future__ import annotations

from collections.abc import Awaitable, Callable
from contextlib import AbstractAsyncContextManager, nullcontext
from pathlib import Path

from plugins.abstraction_base.application.CardErrors import CardErrors, record_card_error, report_card_errors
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
        continue_on_card_error: bool = False,
        identity_resolver: Callable[[Deck[C]], Awaitable[Deck[C]]] | None = None,
        related_cards: Callable[[Deck[C]], Awaitable[list[C]]] | None = None,
    ):
        if not callable(getattr(deck_parser, 'parse_decklist', None)) or not isinstance(getattr(deck_parser, 'accepts_inline', None), bool):
            raise TypeError('GamePlugin requires a deck format with an inline capability')
        if not all(callable(getattr(image_repository, name, None)) for name in ('get_image', 'save_image', 'save_images')):
            raise TypeError('GamePlugin requires an image repository')
        if not callable(decklist_reader) or not callable(execution_scope):
            raise TypeError('GamePlugin requires a reader and an execution scope')
        self.format = deck_parser
        self.image_repository = image_repository
        self.read_decklist = decklist_reader
        self.execution_scope = execution_scope
        self.has_double_sided_cards = has_double_sided_cards
        self.continue_on_card_error = continue_on_card_error
        self.identity_resolver = identity_resolver
        self.related_cards = related_cards

    @property
    def is_inline_format(self) -> bool:
        return self.format.accepts_inline

    async def resolve_card_identities(self, deck: Deck[C]) -> Deck[C]:
        return await self.identity_resolver(deck) if self.identity_resolver is not None else deck

    async def get_related_cards(self, deck: Deck[C]) -> list[C]:
        return await self.related_cards(deck) if self.related_cards is not None else []

    async def _prepare_deck(self, decklist: str | Path) -> Deck[C]:
        text = self.read_decklist(decklist, allow_inline=self.is_inline_format)
        original = await self.format.parse_decklist(text)
        resolved = await self.resolve_card_identities(original)
        deck = resolved.deduplicated()
        additions = await self.get_related_cards(deck)
        if additions:
            deck = Deck(cards=[*deck.cards, *additions]).deduplicated()
        return deck

    async def prepare_deck(self, decklist: str | Path) -> Deck[C]:
        async with self.execution_scope():
            return await self._prepare_deck(decklist)

    async def _parse_deck(self, decklist: str | Path) -> Deck[C]:
        return await self.get_card_images_for_deck(await self._prepare_deck(decklist))

    async def parse_deck(self, decklist: str | Path) -> Deck[C]:
        async with self.execution_scope():
            return await self._parse_deck(decklist)

    async def get_card_images_for_deck(self, deck: Deck[C]) -> Deck[C]:
        errors: CardErrors = []
        for card in deck.cards:
            try:
                card.front_image = await self.image_repository.get_image(card, CardFace.FRONT)
                if self.has_double_sided_cards:
                    card.back_image = await self.image_repository.get_image(card, CardFace.BACK)
            except Exception as error:
                record_card_error(errors, card, error, continue_on_card_error=self.continue_on_card_error)
        report_card_errors('Image errors', errors)
        return deck

    async def save_deck(self, deck: Deck[C]) -> None:
        results = await self.image_repository.save_images(deck.cards)
        if len(results) != len(deck.cards):
            raise ValueError('Repository must return one export result per card')
        # Always propagate a cancelled worker, even under the tolerant policy.
        for result in results:
            if isinstance(result, BaseException) and not isinstance(result, Exception):
                raise result
        errors: CardErrors = []
        for card, result in zip(deck.cards, results):
            if result is not None:
                record_card_error(errors, card, result,
                                  continue_on_card_error=self.continue_on_card_error, print_detail=False)
        report_card_errors('Export errors', errors)

    async def run(self, decklist: str | Path) -> None:
        async with self.execution_scope():
            await self.save_deck(await self._parse_deck(decklist))
