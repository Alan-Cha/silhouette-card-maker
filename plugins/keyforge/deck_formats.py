from enum import Enum
from os.path import isfile
from typing import Callable, List

from plugins.keyforge.archonarcana import entry_to_title, normalize_title
from plugins.keyforge.mastervault import (card_count_tuple, extract_deck_id,
                                           get_deck_card_counts)
from utilities import read_decklist

# Unlike other plugins' parse_deck_helper, this takes an already-aggregated
# (reference, quantity) list rather than raw deck_text + line-matcher callables:
# archon_arcana lines don't state a quantity, so duplicates must be counted first.
def parse_deck_helper(cards: List[card_count_tuple], handle_card: Callable) -> None:
    error_lines = []

    index = 0
    for name, quantity in cards:
        index = index + 1

        print(f'Index: {index}, quantity: {quantity}, name: {name}')
        try:
            handle_card(index, name, quantity)
        except Exception as e:
            print(f'Error: {e}')
            error_lines.append((name, str(e)))

    if len(error_lines) > 0:
        print()
        print(f'{len(error_lines)} card(s) did not work:')
        for name, error in error_lines:
            print(f'  - {name} ({error})')

def read_lines(deck_text: str):
    for raw_line in deck_text.splitlines():
        line = raw_line.strip()

        # Skip blank lines and comments.
        if not line or line.startswith('#') or line.startswith('//'):
            continue

        yield line

def parse_archon_arcana(deck_text: str, handle_card: Callable) -> None:
    # Aggregate repeated cards into quantities, keyed by normalized title. A dict
    # preserves insertion order, so this also keeps cards in first-seen order.
    cards = {}

    for line in read_lines(deck_text):
        key = normalize_title(entry_to_title(line))

        if key not in cards:
            cards[key] = [line, 0]

        cards[key][1] += 1

    parse_deck_helper([(reference, quantity) for reference, quantity in cards.values()], handle_card)

def parse_deck_url(deck_text: str, handle_card: Callable) -> None:
    if isfile(deck_text):
        deck_text = read_decklist(deck_text)

    cards = []
    error_lines = []

    # Each line is a deck URL. Master Vault and Decks of KeyForge share the same deck ID,
    # so both are resolved through Master Vault regardless of which format was selected.
    for line in read_lines(deck_text):
        try:
            deck_id = extract_deck_id(line)
            cards.extend(get_deck_card_counts(deck_id))
        except Exception as e:
            print(f'Error: {e}')
            error_lines.append((line, str(e)))

    if len(error_lines) > 0:
        print()
        print(f'{len(error_lines)} deck(s) did not work:')
        for line, error in error_lines:
            print(f'  - {line} ({error})')

    parse_deck_helper(cards, handle_card)

class DeckFormat(str, Enum):
    ARCHON_ARCANA = 'archon_arcana'
    MASTER_VAULT_URL = 'master_vault_url'
    DECKS_OF_KEYFORGE_URL = 'decks_of_keyforge_url'

def parse_deck(deck_text: str, format: DeckFormat, handle_card: Callable) -> None:
    if format == DeckFormat.ARCHON_ARCANA:
        parse_archon_arcana(deck_text, handle_card)
    elif format in (DeckFormat.MASTER_VAULT_URL, DeckFormat.DECKS_OF_KEYFORGE_URL):
        parse_deck_url(deck_text, handle_card)
    else:
        raise ValueError('Unrecognized deck format.')
