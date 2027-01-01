from __future__ import annotations

from re import Match, Pattern
from abc import abstractmethod
from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.abstraction_base.domain.Card import C, Card, InvalidCardEntry


class RegexDeckFormat(DeckFormat[C]):
    PATTERN: Pattern[str]
    strip_entries = False
    positive_quantity_group: int | str | None = None

    def __init__(self, decklist_delimiter: str | None = None):
        if not isinstance(getattr(self, 'PATTERN', None), Pattern):
            raise ValueError(f'{type(self).__name__}: configure a compiled PATTERN')
        super().__init__(decklist_delimiter)

    def match_entry(self, entry: str) -> Match[str] | None:
        return self.PATTERN.match(entry.strip() if self.strip_entries else entry)

    async def validate_match(self, match: Match[str]) -> bool:
        return (self.positive_quantity_group is None
                or int(match.group(self.positive_quantity_group)) > 0)

    async def parse_entry(self, entry: str, index: int) -> C | None:
        match = self.match_entry(entry)
        if match and await self.validate_match(match):
            return await self.extract_card(match, index)
        return None

    @abstractmethod
    async def extract_card(self, match: Match[str], index: int) -> C | None:
        """Map a match to the declared card type."""
        raise NotImplementedError


class NamedRegexDeckFormat(RegexDeckFormat[Card]):
    """Default extraction for ordinary cards, not arbitrary card subtypes."""
    name_from_id = False
    uppercase_name = False

    async def extract_card(self, match: Match[str], index: int) -> Card | None:
        """Construct ordinary cards from named captures; specialized formats override."""
        groups = match.groupdict()
        name = groups.get('name')
        card_id = groups.get('id')
        name = name.strip() if name is not None else None
        card_id = card_id.strip() if card_id is not None else None
        if name is None and self.name_from_id:
            name = card_id
        if name is not None and self.uppercase_name:
            name = name.upper()
        identifier = card_id if card_id is not None else name
        if identifier is None:
            raise InvalidCardEntry("A card requires an identifier")
        return Card.from_entry(
            id=identifier,
            name=name,
            quantity=groups.get('quantity') if groups.get('quantity') is not None else 1,
            index=index,
        )
