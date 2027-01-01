from re import compile, IGNORECASE

from plugins.mtg.application.MoxfieldDeckFormat import MoxfieldDeckFormat
from plugins.mtg.domain.MTGCard import MTGCard


class MTGADeckFormat(MoxfieldDeckFormat):
    PATTERN = compile(r'^(\d+)x?\s+(.+?)\s+\((\w+)\)\s+([^\s]+)', IGNORECASE)
    FALLBACK_PATTERN = compile(r'^(\d+)x?\s+(.+)$', IGNORECASE)

    def match_entry(self, entry):
        return super().match_entry(entry) or self.FALLBACK_PATTERN.match(entry.strip())

    async def extract_card(self, match, index):
        if match.re is self.PATTERN:
            return await super().extract_card(match, index)
        quantity, name = match.groups()
        return MTGCard.from_card_data(name, quantity, index)
