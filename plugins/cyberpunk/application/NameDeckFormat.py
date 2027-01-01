from re import Match, compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat
from plugins.abstraction_base.domain.Card import Card
from plugins.cyberpunk.application.PrintingResolverPort import PrintingResolverLike


class NameDeckFormat(NamedRegexDeckFormat):
    """Melee and simulator exports contain quantities and full card names."""

    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>\S.*?)$')
    strip_entries = True

    def __init__(self, printing_resolver: PrintingResolverLike):
        if not callable(getattr(printing_resolver, 'find_default_printing', None)):
            raise TypeError('Cyberpunk name deck formats require a printing resolver')
        self.printing_resolver = printing_resolver
        super().__init__()

    async def extract_card(self, match: Match[str], index: int) -> Card | None:
        card = await super().extract_card(match, index)
        if card is None:
            return None
        card_name = match.group('name')
        printing = await self.printing_resolver.find_default_printing(card_name)
        if printing is None:
            # Never use a name as a printing ID or silently omit an unresolved card.
            raise ValueError(f'Unable to resolve the default Cyberpunk printing for "{card_name}"')
        card.id = printing.printing_id
        card.name = printing.slug
        return card
