from collections.abc import Awaitable, Callable, Iterable
from typing import TypeVar

from plugins.abstraction_base.domain.Card import C, InvalidCardEntry
from plugins.abstraction_base.domain.Deck import Deck

E = TypeVar('E')


async def parse_entries(entries: Iterable[E],
                        parse_entry: Callable[[E, int], Awaitable[C | None]]) -> Deck[C]:
    """Map source entries; only accepted entries consume a placement."""
    cards: list[C] = []
    for entry in entries:
        try:
            card = await parse_entry(entry, len(cards) + 1)
        except InvalidCardEntry:
            continue
        if card is not None:
            cards.append(card)
    return Deck(cards)
