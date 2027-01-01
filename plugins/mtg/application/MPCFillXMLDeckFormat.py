from xml.etree import ElementTree as ET

from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.domain.Deck import Deck
from plugins.mtg.domain.MPCFillCard import MPCFillCard


class MPCFillXMLDeckFormat(DeckFormatLike[MPCFillCard]):
    accepts_inline = False

    def _parse_slot(self, card_line: dict, index: int) -> MPCFillCard | None:
        if not card_line.get('front_id'):
            return None
        return MPCFillCard.from_slot(
            index, card_line['front_id'], card_line['front_name'],
            card_line.get('back_id', ''), card_line.get('back_name', ''),
        )

    async def parse_decklist(self, decklist: str) -> Deck[MPCFillCard]:
        root = ET.fromstring(decklist)
        quantity = int(root.findtext('details/quantity', '0'))
        if quantity < 0:
            raise ValueError('Invalid MPCFill quantity')
        fronts = root.find('fronts')
        if fronts is None:
            raise ValueError('No fronts found in decklist')
        slots = [{} for _ in range(quantity)]
        for side in ('front', 'back'):
            for entry in root.findall(f'{side}s/card'):
                image_id = (entry.findtext('id') or '').strip()
                name = (entry.findtext('name') or '').strip()
                name = name.rsplit('.', 1)[0]
                if not image_id or not name:
                    raise ValueError(f'Invalid MPCFill {side} entry: missing ID or name')
                for value in (entry.findtext('slots') or '').split(','):
                    slot = int(value)
                    if not 0 <= slot < quantity:
                        raise ValueError(f'MPCFill slot out of range: {slot}')
                    id_key, name_key = f'{side}_id', f'{side}_name'
                    assignment = slots[slot]
                    if id_key in assignment and (assignment[id_key], assignment[name_key]) != (image_id, name):
                        raise ValueError(f'Conflicting MPCFill {side} artwork assignments for slot {slot}')
                    assignment[id_key] = image_id
                    assignment[name_key] = name

        cards = []
        for index, slot in enumerate(slots, start=1):
            card = self._parse_slot(slot, index)
            if card is not None:
                cards.append(card)
            else:
                print(f'Warning: Slot {index} has no front image, skipping')
        return Deck(cards=cards)
