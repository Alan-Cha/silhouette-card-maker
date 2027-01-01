from __future__ import annotations

from copy import copy
from dataclasses import dataclass
from typing import Generic

from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardIdentity import canonical_card_id


@dataclass
class Deck(Generic[C]):
    cards: list[C]

    def deduplicated(self) -> Deck[C]:
        """Merge physical copies in input order without changing the source."""
        merged: dict[str, C] = {}
        for card in self.cards:
            identity = canonical_card_id(card.id)
            if identity not in merged:
                representative = copy(card)
                representative.placements = list(card.placements)
                merged[identity] = representative
            else:
                merged[identity].placements.extend(card.placements)
        return Deck(cards=list(merged.values()))
