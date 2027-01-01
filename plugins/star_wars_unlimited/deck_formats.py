from enum import Enum
from json import dumps, loads
from re import compile
from typing import Callable, Tuple

from plugins.star_wars_unlimited.swudb import fetch_name_and_title

card_data_tuple = Tuple[str, str, str, int] # Name, Title, Card Number, Quantity

def parse_deck_helper(deck_text: str, handle_card: Callable, deck_splitter: Callable, is_card_line: Callable[[str], bool], extract_card_data: Callable[[str], card_data_tuple], index: int = 0) -> int:
    error_lines = []

    deck = deck_splitter(deck_text)
    for line in deck:
        if is_card_line(line):
            index += 1

            name, title, card_id, quantity = extract_card_data(line)

            parts = [f'Index: {index}', f'quantity: {quantity}']
            if card_id: parts.append(f'card ID: {card_id}')
            if name: parts.append(f'name: {name}')
            if title: parts.append(f'title: {title}')
            print(', '.join(parts))

            try:
                handle_card(index, name, title, quantity)
            except Exception as e:
                print(f'Error: {e}')
                error_lines.append((line, e))
        else:
            print(f'Skipping: "{line}"')

    if len(error_lines) > 0:
        print(f'Errors: {error_lines}')

    return index

def parse_swudb_json(deck_text: str, handle_card: Callable) -> None:
    error_lines = []

    data = loads(deck_text)

    # Get cards from leader, second leader (Twin Suns decks), base, deck, and sideboard
    cards = []
    leader = data.get("leader")
    if leader is not None:
        cards.append(leader)
    second_leader = data.get("secondleader")
    if second_leader is not None:
        cards.append(second_leader)
    base = data.get("base")
    if base is not None:
        cards.append(base)
    cards = cards + data.get("deck", [])
    cards = cards + data.get("sideboard", [])

    for index, card in enumerate(cards, start=1):
        card_id = card.get("id")
        quantity = card.get("count", 1)

        try:
            name, title = fetch_name_and_title(card_id)

            parts = [f'Index: {index}', f'quantity: {quantity}']
            if card_id: parts.append(f'card ID: {card_id}')
            if name: parts.append(f'name: {name}')
            if title: parts.append(f'title: {title}')
            print(', '.join(parts))

            handle_card(index, name, title, quantity)
        except Exception as e:
            print(f'Error: {e}')
            error_lines.append((card_id, e))

    if len(error_lines) > 0:
        print(f'Errors: {error_lines}')

def parse_melee(deck_text: str, handle_card: Callable) -> None:
    pattern = compile(r'^(\d+)\s*\|\s*([\w\'\-]+(?:\s+[\w\'\-]+)*)\s*(?:\|\s*(.+))?$') # '{Quantity} {Name} | {Title}'

    def split_melee_deck(deck_text: str):
        return deck_text.strip().split('\n')

    def is_melee_line(line) -> bool:
        return bool(pattern.match(line))

    def extract_melee_card_data(line) -> card_data_tuple:
        match = pattern.match(line)
        if match:
            name = match.group(2).strip()
            title = match.group(3)
            quantity = int( match.group(1).strip() )

            return (name, '' if title is None else title.strip(), '', quantity)

    parse_deck_helper(deck_text, handle_card, split_melee_deck, is_melee_line, extract_melee_card_data)

def parse_picklist(deck_text: str, handle_card: Callable) -> None:
    # Picklist format: [ ] Name | Title (optional)
    # followed by a line with card IDs that we skip
    # Pattern allows for various characters in names and titles
    pattern = compile(r'^((?:\[\s*\]\s*)+)\s*(.+?)\s*(?:\|\s*(.+))?$')

    def split_picklist_deck(deck_text: str):
        return deck_text.strip().split('\n')

    def is_picklist_line(line) -> bool:
        # Skip empty lines, separator lines (-----), and header lines
        stripped = line.strip()
        if not stripped or stripped.startswith('-') or stripped.startswith('Picklist:'):
            return False
        # Skip card ID lines (e.g., "LAW 003, LAW 267")
        if not stripped.startswith('[') and compile(r'^[A-Z]{2,}\s+\d').match(stripped):
            return False
        return bool(pattern.match(line))

    def extract_picklist_card_data(line) -> card_data_tuple:
        match = pattern.match(line)
        if match:
            quantity_group = match.group(1).strip()
            name = match.group(2).strip()
            title = match.group(3)
            quantity = quantity_group.count('[ ]') if quantity_group else 1

            return (name, '' if title is None else title.strip(), '', quantity)

    parse_deck_helper(deck_text, handle_card, split_picklist_deck, is_picklist_line, extract_picklist_card_data)

class DeckFormat(str, Enum):
    MELEE = 'melee'
    PICKLIST = 'picklist'
    SWUDB_JSON = 'swudb_json'

def parse_deck(deck_text: str, format: DeckFormat, handle_card: Callable) -> None:
    if format == DeckFormat.SWUDB_JSON:
        return parse_swudb_json(deck_text, handle_card)
    elif format == DeckFormat.MELEE:
        return parse_melee(deck_text, handle_card)
    elif format == DeckFormat.PICKLIST:
        return parse_picklist(deck_text, handle_card)
    else:
        raise ValueError('Unrecognized deck format.')
