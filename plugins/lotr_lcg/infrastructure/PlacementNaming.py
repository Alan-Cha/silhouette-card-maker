from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.infrastructure.StringManipulation import clean_file_name
from plugins.lotr_lcg.domain.LotRCard import LotRCard


def lotr_placement_stem(card: Card, placement: int, copy_number: int) -> str:
    code = card.card_code if isinstance(card, LotRCard) else card.id
    return f'{placement}_{clean_file_name(str(code))}_{clean_file_name(str(card.name))}_{copy_number}'
