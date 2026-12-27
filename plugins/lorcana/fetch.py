import os
import sys

import click

# Add parent directory to path to allow imports when run as a script
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, REPO_ROOT)

from plugins.lorcana.deck_formats import DeckFormat, parse_deck
from plugins.lorcana.lorcast import get_handle_card
from utilities import configure_console_encoding, ensure_directory, read_decklist

front_directory = os.path.join(REPO_ROOT, 'game', 'front')

@click.command()
@click.argument('deck_path')
@click.argument('format', type=click.Choice([t.value for t in DeckFormat], case_sensitive=False))

def cli(
    deck_path: str,
    format: DeckFormat,
):
    ensure_directory(front_directory)
    if not os.path.isfile(deck_path):
        print(f'{deck_path} is not a valid file.')
        return

    deck_text = read_decklist(deck_path)

    parse_deck(
        deck_text,
        format,
        get_handle_card(
            front_directory
        )
    )

if __name__ == '__main__':
    configure_console_encoding()
    cli()
