from collections.abc import Mapping
from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.star_wars_unlimited.application.CardMetadataPort import CardMetadataLike
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard


class SWUDBJSONDeckFormat(DeckFormat[StarWarsUnlimitedCard]):
    def __init__(self, metadata_searcher: CardMetadataLike):
        if not callable(getattr(metadata_searcher, 'get_card_name_and_title', None)):
            raise TypeError('SWUDB deck formats require a card metadata resolver')
        self.metadata_searcher = metadata_searcher
        super().__init__()

    async def parse_entry(self, card_line, index):
        if not isinstance(card_line, Mapping):
            return None
        card = StarWarsUnlimitedCard.from_entry(
            id=card_line.get('id'), name=None, title=None,
            quantity=card_line.get('count'), index=index,
        )
        resolved = await self.metadata_searcher.get_card_name_and_title(card)
        if resolved is None:
            return None
        name, title = resolved
        return StarWarsUnlimitedCard.from_card_data(name, title, card.quantity, index)

    def iter_card_entries(self, decklist):
        data = loads(decklist)
        if not isinstance(data, dict):
            raise ValueError('SWUDB decklist must be a JSON object')
        card_lists = []
        for section in ('deck', 'sideboard'):
            cards = data.get(section)
            if cards is None:
                cards = []
            if not isinstance(cards, list):
                raise ValueError(f'SWUDB {section} must be a list of cards')
            card_lists.append(cards)
        # Twin Suns exports use the optional "secondleader" field. Missing
        # leaders consume no placement, so single-leader exports are unchanged.
        for section in ('leader', 'secondleader', 'base'):
            if data.get(section):
                yield data[section]
        for cards in card_lists:
            yield from cards
