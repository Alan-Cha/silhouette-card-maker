from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.riftbound.domain.RiftboundCard import RiftboundCard

class TTSDeckFormat(RegexDeckFormat[RiftboundCard]):

    PATTERN = compile(r'^([A-Z0-9]+)-(\d+[a-z]?)-(\d+)$') # '{Set ID}-{Card ID}-{Art Number}'
    ALTERNATE_ART_SUFFIX = 'a'

    default_decklist_delimiter = ' '

    def iter_card_entries(self, decklist: str):
        if self.deck_splitter_delimiter == ' ':
            return decklist.split()
        return super().iter_card_entries(decklist)

    async def extract_card(self, match, index):
        card_number = f'{ match.group(1).strip() }-{ match.group(2).strip() }'

        if int(match.group(3)) > 1 and not card_number.endswith(self.ALTERNATE_ART_SUFFIX):
            card_number = f'{card_number}{self.ALTERNATE_ART_SUFFIX}' # Assume that the desired art is the alternate art

        return RiftboundCard.from_entry(
            id=card_number,
            name=None,
            quantity=1,
            index=index,
            card_number=card_number,
        )
