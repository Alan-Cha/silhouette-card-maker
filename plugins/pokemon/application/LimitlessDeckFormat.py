from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import RegexDeckFormat
from plugins.pokemon.domain.PokemonCard import PokemonCard

class LimitlessDeckFormat(RegexDeckFormat[PokemonCard]):

    PATTERN = compile(r'^(\d+)\s(.+)\s(\S+)\s(\S+)$') # '{Quantity} {Name} {Set} {Number}'

    async def extract_card(self, match, index):
        card_name = match.group(2).strip()
        quantity = int(match.group(1).strip())
        set_id = match.group(3).strip()
        card_number = match.group(4).strip()
        return PokemonCard.from_entry(
            id=f'{set_id} {card_number}',
            name=card_name,
            quantity=quantity,
            index=index,
            set=set_id,
            card_number=card_number,
        )
