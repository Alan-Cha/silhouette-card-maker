from collections.abc import Iterable
from re import compile
from typing import Any

from plugins.abstraction_base.domain.Card import Card, InvalidCardEntry
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher


class CyberpunkDeckSearcher(JSONDeckSearcher[Card]):
    URL_PATTERNS = (compile(r'https:\/\/cyberpunktcg.com\/decks\/(.+)'),)
    API_TEMPLATE = 'https://api.netdeck.gg/api/cyberpunk/decks/{deck_id}'

    def iter_card_entries(self, data: dict[str, Any]) -> Iterable[Any]:
        for zone in data.get('zones') or []:
            yield from zone.get('cards') or []

    async def parse_entry(self, entry: Any, index: int) -> Card | None:
        if not isinstance(entry, dict) or not isinstance(card := entry.get('card'), dict):
            return None
        slug = card.get('slug')
        if not isinstance(slug, str) or not slug.strip():
            raise InvalidCardEntry('A Cyberpunk printing requires a nonempty card slug')
        return Card.from_entry(id=card.get('printing_id'), name=slug,
                               quantity=entry.get('quantity'), index=index)
