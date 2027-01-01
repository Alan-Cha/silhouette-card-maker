from json import loads

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.arkham_horror_lcg.domain.ArkhamCard import ArkhamCard


def slot_entries(data: dict):
    slots = dict(data.get('slots', {}))
    investigator = data.get('investigator_code')
    if investigator:
        slots[investigator] = slots.get(investigator, 0) + 1
    return slots.items()


async def parse_slot(entry, index: int) -> ArkhamCard:
    code, quantity = entry
    return ArkhamCard.from_entry(id=code, name=code, quantity=quantity, index=index)


class ArkhamDBJSONDeckFormat(DeckFormat[ArkhamCard]):
    def iter_card_entries(self, decklist: str):
        return slot_entries(loads(decklist))

    async def parse_entry(self, entry, index: int) -> ArkhamCard:
        return await parse_slot(entry, index)
