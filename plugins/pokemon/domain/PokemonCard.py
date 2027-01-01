from __future__ import annotations

from dataclasses import dataclass

from plugins.abstraction_base.domain.Card import Card

@dataclass
class PokemonCard(Card):
    card_number: str
    set: str
