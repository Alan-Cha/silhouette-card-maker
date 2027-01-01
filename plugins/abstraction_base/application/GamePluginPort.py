from __future__ import annotations

from abc import abstractmethod

from pathlib import Path
from typing import Protocol

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.Deck import Deck


class GamePluginLike(Protocol[C]):
    """Inbound deck-processing lifecycle. Invalid documents and cancellation propagate; configured policies may report and tolerate per-card failures."""

    @abstractmethod
    async def prepare_deck(self, decklist: str | Path) -> Deck[C]:
        ...

    @abstractmethod
    async def parse_deck(self, decklist: str | Path) -> Deck[C]:
        ...

    @abstractmethod
    async def save_deck(self, deck: Deck[C]) -> None:
        ...

    @abstractmethod
    async def run(self, decklist: str | Path) -> None:
        ...
