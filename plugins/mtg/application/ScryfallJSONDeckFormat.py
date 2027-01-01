from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class ScryfallJSONDeckFormat(DeckFormat[MTGCard]):
    def valid_entry(self, card_line):
        digest = card_line.get('card_digest') or {}
        return bool(digest.get('name'))

    def iter_card_entries(self, decklist):
        for entries in loads(decklist).get('entries', {}).values():
            yield from entries

    async def parse_entry(self, card_line, index):
        if not self.valid_entry(card_line):
            return None
        try:
            digest = card_line['card_digest']
            urls = digest.get('image_uris') or {}
            return MTGCard.from_card_data(
                digest['name'], card_line.get('count', 1), index,
                digest.get('set'), digest.get('collector_number'),
                urls.get('front'), urls.get('back'),
            )
        except ValueError as error:
            print(f'Warning: invalid Scryfall card: {error}')
            return None
