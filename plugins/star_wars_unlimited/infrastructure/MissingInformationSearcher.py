from re import compile

from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request, memoized_lookup
from plugins.star_wars_unlimited.domain.StarWarsUnlimitedCard import StarWarsUnlimitedCard

from plugins.star_wars_unlimited.application.CardMetadataPort import CardMetadataLike


class MissingInformationSearcher(CardMetadataLike):

    CARD_ID_PATTERN = compile(r'([A-Z][A-Z0-9]*)_(\d+)')
    CARD_NAME_DUEL_PATTERN = compile(r'(.+) \/\/.+') # Chancellor Palpatine // Darth Sidious from TWI_017
    
    SWUDB_CARD_NUMBER_URL_TEMPLATE = 'https://api.swu-db.com/cards/{SET_ID}/{SET_NUMBER}?format=json'

    async def get_card_name_and_title(self, card: StarWarsUnlimitedCard) -> tuple[str, str] | None:
        return await memoized_lookup(('swu-card-metadata', card.id), lambda: self._lookup(card))

    async def _lookup(self, card: StarWarsUnlimitedCard) -> tuple[str, str] | None:
        match = self.CARD_ID_PATTERN.fullmatch(card.id) if isinstance(card.id, str) else None
        if match:
            set_id = match.group(1).strip().lower()
            set_number = int(match.group(2).strip())

            # Query for card name
            url = self.SWUDB_CARD_NUMBER_URL_TEMPLATE.format(SET_ID=set_id, SET_NUMBER=set_number)
            request_response = await perform_web_request(url)
            if request_response is None:
                return None
            card_information = decode_json_response(request_response, url)
            name = card_information.get('Name')
            if not name:
                return None
            name_match = self.CARD_NAME_DUEL_PATTERN.match(name)
            if name_match:
                name = name_match.group(1).strip()

            title = card_information.get('Subtitle') or '' if card_information.get('Type') != 'Base' else ''

            # These are incorrectly hosted by swu-db
            if name == 'Darth Tyrannus':
                name = 'Darth Tyranus'
            if title == 'Darth Tyrannus':
                title = 'Darth Tyranus'

            return (name, title)