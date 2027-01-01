from __future__ import annotations

from dataclasses import dataclass
from re import compile

from plugins.abstraction_base.domain.Card import Card

@dataclass
class RiftboundCard(Card):
    card_number: str | None

    def resolve_number(self, number: str | None) -> None:
        self.card_number = number
        if number is not None:
            self.id = number


_ALTERNATE_ART_PATTERN = compile(r'^([A-Z0-9]+-\d+)a$')


def base_artwork_number(number: str) -> str | None:
    match = _ALTERNATE_ART_PATTERN.fullmatch(number)
    return match.group(1) if match else None
