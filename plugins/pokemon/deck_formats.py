import json
from collections import Counter
from enum import Enum
from re import compile
from typing import Callable, Tuple

card_data_tuple = Tuple[str, int, str, str] # Name, Quantity, Set ID, Card Number

def parse_deck_helper(deck_text: str, handle_card: Callable, is_card_line: Callable[[str], bool], extract_card_data: Callable[[str], card_data_tuple]) -> None:
    error_lines = []

    index = 0
    for line in deck_text.strip().split('\n'):
        if is_card_line(line):
            index = index + 1

            name, quantity, set_id, card_no = extract_card_data(line)

            parts = [f'Index: {index}', f'quantity: {quantity}']
            if name: parts.append(f'name: {name}')
            if set_id: parts.append(f'set: {set_id}')
            if card_no: parts.append(f'card number: {card_no}')
            print(', '.join(parts))
            try:
                handle_card(index, name, set_id, card_no, quantity)
            except Exception as e:
                print(f'Error: {e}')
                error_lines.append((line, e))

        else:
            print(f'Skipping: "{line}"')

    if len(error_lines) > 0:
        print(f'Errors: {error_lines}')

def parse_limitless(deck_text: str, handle_card: Callable) -> None:
    pattern = compile(r'^(\d+)\s(.+)\s(\S+)\s(\S+)$') # '{Quantity} {Name} {Set} {Number}'

    def is_limitless_line(line) -> bool:
        return bool(pattern.match(line))

    def extract_limitless_card_data(line) -> card_data_tuple:
        match = pattern.match(line)
        if match:
            card_name = match.group(2).strip()
            quantity = int(match.group(1).strip())
            set_id = match.group(3).strip()
            card_number = match.group(4).strip()

            return (card_name, quantity, set_id, card_number)

    parse_deck_helper(deck_text, handle_card, is_limitless_line, extract_limitless_card_data)

def parse_pokemoncardio_tts(deck_text: str, handle_card: Callable) -> None:
    # The "TTS (Tabletop Simulator)" export from pokemoncard.io is a JSON array
    # of strings. The first string is a header, such as "Exported from
    # https://pokemoncard.io". Each other string is one copy of a card, as
    # '{set ID}-{card number}', such as 'sv8pt5-4' or 'swshp-SWSH001'. Copies
    # of the same card are next to each other, so they are counted into one
    # line with a quantity. The export has no card names.
    pattern = compile(r'^([A-Za-z0-9]+)-([A-Za-z0-9]+)$') # '{Set ID}-{Card Number}'

    if not deck_text.strip():
        return

    try:
        entries = json.loads(deck_text)
    except json.JSONDecodeError as e:
        raise ValueError(f'Could not read the decklist as a JSON array: {e}')

    if not isinstance(entries, list):
        raise ValueError('The decklist must be a JSON array of card codes.')

    card_codes = Counter()
    for entry in entries:
        if isinstance(entry, str) and pattern.match(entry.strip()):
            card_codes[entry.strip()] += 1
        else:
            print(f'Skipping: "{entry}"')

    if not card_codes:
        return

    lines = '\n'.join(f'{quantity} {card_code}' for card_code, quantity in card_codes.items())
    line_pattern = compile(r'^(\d+) ([A-Za-z0-9]+)-([A-Za-z0-9]+)$') # '{Quantity} {Set ID}-{Card Number}'

    def is_pokemoncardio_tts_line(line) -> bool:
        return bool(line_pattern.match(line))

    def extract_pokemoncardio_tts_card_data(line) -> card_data_tuple:
        match = line_pattern.match(line)
        if match:
            quantity = int(match.group(1))
            set_id = match.group(2)
            card_number = match.group(3)

            return ('', quantity, set_id, card_number)

    parse_deck_helper(lines, handle_card, is_pokemoncardio_tts_line, extract_pokemoncardio_tts_card_data)

class DeckFormat(str, Enum):
    LIMITLESS = 'limitless'
    POKEMONCARDIO_TTS = 'pokemoncardio_tts'

def parse_deck(deck_text: str, format: DeckFormat, handle_card: Callable) -> None:
    if format == DeckFormat.LIMITLESS:
        return parse_limitless(deck_text, handle_card)
    elif format == DeckFormat.POKEMONCARDIO_TTS:
        return parse_pokemoncardio_tts(deck_text, handle_card)
    else:
        raise ValueError('Unrecognized deck format.')
