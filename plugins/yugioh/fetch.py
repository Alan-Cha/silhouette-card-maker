import os
import sys
import click

# Add parent directory to path to allow imports when run as a script
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, REPO_ROOT)

from plugins.yugioh.deck_formats import DeckFormat, parse_deck
from plugins.yugioh.ygoprodeck import fetch_card_art
from utilities import configure_console_encoding, ensure_directory

front_directory = os.path.join(REPO_ROOT, 'game', 'front')
double_sided_directory = os.path.join(REPO_ROOT, 'game', 'double_sided')

@click.command()
@click.argument('deck_path')
@click.argument('format', type=click.Choice([t.value for t in DeckFormat], case_sensitive=False))

def cli(deck_path: str, format: DeckFormat):
    ensure_directory(front_directory)
    ensure_directory(double_sided_directory)
    if format != DeckFormat.YDKE and not os.path.isfile(deck_path):
        print(f'{deck_path} is not a valid file.')
        return

    cards = parse_deck(deck_path, format)

    # Record a card that fails and continue, as the other plugins do, so one
    # bad passcode or failed request does not lose the rest of the deck.
    error_lines = []
    for passcode, quantity in cards.items():
        try:
            fetch_card_art(passcode, quantity, front_directory)
        except Exception as e:
            print(f'Error: {e}')
            error_lines.append((passcode, e))

    if len(error_lines) > 0:
        print(f'Errors: {error_lines}')

if __name__ == '__main__':
    configure_console_encoding()
    cli()
