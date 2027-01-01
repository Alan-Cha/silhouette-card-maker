from collections.abc import Iterable
from re import Match, compile

from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher
from plugins.arkham_horror_lcg.application.ArkhamDBJSONDeckFormat import parse_slot, slot_entries
from plugins.arkham_horror_lcg.domain.ArkhamCard import ArkhamCard
from plugins.arkham_horror_lcg.infrastructure.ProviderConfig import API_BASE, ARKHAM_JSON_HEADERS, ARKHAM_POLICY


class ArkhamDBDeckSearcher(JSONDeckSearcher[ArkhamCard]):
    URL_PATTERNS = (compile(r'https?://arkhamdb\.com/(deck|decklist)/view/(\d+)'),)

    def request_for_match(self, match: Match[str]) -> tuple[str, dict]:
        kind, deck_id = match.groups()
        return f'{API_BASE}/{kind}/{deck_id}.json', {'policy': ARKHAM_POLICY, 'headers': ARKHAM_JSON_HEADERS}

    def iter_card_entries(self, data: dict) -> Iterable[tuple[str, int]]:
        # A JSON error response must not silently become an empty deck.
        if not isinstance(data, dict) or not isinstance(data.get('slots'), dict):
            raise ValueError(
                'ArkhamDB did not return a deck with a slots object. '
                'Verify the deck ID and public sharing settings, or use an exported JSON file.'
            )
        return slot_entries(data)

    async def parse_entry(self, entry: tuple[str, int], index: int) -> ArkhamCard:
        return await parse_slot(entry, index)
