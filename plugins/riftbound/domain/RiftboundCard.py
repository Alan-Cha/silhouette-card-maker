from __future__ import annotations

from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card

@dataclass
class RiftboundCard(Card):
    card_number: str | None

    def resolve_number(self, number: str | None) -> None:
        self.card_number = number
        if number is not None:
            self.id = number
