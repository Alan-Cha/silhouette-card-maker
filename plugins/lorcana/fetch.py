import os
import sys

import click

# Add parent directory to path to allow imports when run as a script
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, REPO_ROOT)

from plugins.lorcana.common import DreambornLanguage, ImageServer
from plugins.lorcana.deck_formats import DeckFormat, parse_deck
from plugins.lorcana.dreamborn import get_handle_card as get_dreamborn_handle_card
from plugins.lorcana.lorcast import get_handle_card as get_lorcast_handle_card
from utilities import configure_console_encoding, ensure_directory, read_decklist

front_directory = os.path.join(REPO_ROOT, 'game', 'front')

@click.command()
@click.argument('deck_path')
@click.argument('format', type=click.Choice([t.value for t in DeckFormat], case_sensitive=False))
@click.option('--source', default=ImageServer.LORCAST.value, type=click.Choice([t.value for t in ImageServer], case_sensitive=False), show_default=True, help="The desired image source.")
@click.option('--prefer_lang', multiple=True, type=click.Choice([lang.value for lang in DreambornLanguage], case_sensitive=False), help="Preferred language for card images. Use multiple times for a priority list. Falls back to English if none are available. Requires --source dreamborn.")

def cli(
    deck_path: str,
    format: DeckFormat,
    source: ImageServer,
    prefer_lang: tuple,
):
    if prefer_lang and source != ImageServer.DREAMBORN:
        raise click.UsageError('--prefer_lang requires --source dreamborn. Lorcast only has English card images.')

    ensure_directory(front_directory)
    if not os.path.isfile(deck_path):
        print(f'{deck_path} is not a valid file.')
        return

    deck_text = read_decklist(deck_path)

    if source == ImageServer.DREAMBORN:
        handle_card = get_dreamborn_handle_card(
            [DreambornLanguage(lang) for lang in prefer_lang],
            front_directory
        )
    else:
        handle_card = get_lorcast_handle_card(
            front_directory
        )

    parse_deck(
        deck_text,
        format,
        handle_card
    )

if __name__ == '__main__':
    configure_console_encoding()
    cli()
