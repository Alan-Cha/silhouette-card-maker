"""Adapt per-card metadata resolution to the existing deck-resolution hook."""
from collections.abc import Awaitable, Callable

from plugins.abstraction_base.application.CardErrors import CardErrors, record_card_error, report_card_errors
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


async def resolve_deck_cards(deck: Deck[C], *, resolve: Callable[[C], Awaitable[C]],
                             continue_on_card_error: bool = True) -> Deck[C]:
    """Keep successful entries and their original physical placements."""
    cards: list[C] = []
    errors: CardErrors = []
    for card in deck.cards:
        try:
            cards.append(await resolve(card))
        except Exception as error:
            record_card_error(errors, card, error, continue_on_card_error=continue_on_card_error)
    report_card_errors('Card resolution errors', errors)
    return Deck(cards)
