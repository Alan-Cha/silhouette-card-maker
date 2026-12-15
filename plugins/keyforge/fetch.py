import sys
from os import path

from click import Choice, argument, command

# Add parent directory to path to allow imports when run as a script
REPO_ROOT = path.abspath(path.join(path.dirname(__file__), '..', '..'))
sys.path.insert(0, REPO_ROOT)

from plugins.keyforge.archonarcana import get_handle_card
from plugins.keyforge.deck_formats import DeckFormat, parse_deck
from utilities import ensure_directory, read_decklist

front_directory = path.join(REPO_ROOT, 'game', 'front')

@command()
@argument('deck_path')
@argument('format', type=Choice([t.value for t in DeckFormat], case_sensitive=False))

def cli(deck_path: str, format: DeckFormat):
    ensure_directory(front_directory)

    if format in (DeckFormat.MASTER_VAULT_URL, DeckFormat.DECKS_OF_KEYFORGE_URL):
        deck_text = deck_path
    else:
        if not path.isfile(deck_path):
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
    cli()
