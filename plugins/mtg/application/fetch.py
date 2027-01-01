from asyncio import run
from pathlib import Path
from sys import path

from click import Choice, command, option

# Support running the plugin directly, like the other plugins.
if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from plugins.abstraction_base.infrastructure.CommandLineAdapter import execute_plugin, fetch_arguments, run_cli
from plugins.mtg.bootstrap import MTGDeckFormats, MTGPlugin
from plugins.mtg.domain.ScryfallLanguage import ScryfallLanguage
from plugins.mtg.domain.ScryfallOptions import ScryfallOptions

@command()
@fetch_arguments(MTGDeckFormats)
@option('-i', '--ignore_set_and_collector_number', default=False, is_flag=True, show_default=True,
        help='Ignore provided sets and collector numbers when fetching cards.')
@option('--prefer_older_sets', default=False, is_flag=True, show_default=True,
        help='Prefer fetching cards from older sets if sets are not provided.')
@option('-s', '--prefer_set', multiple=True,
        help='Prefer printing sets, in priority order. Repeat for multiple sets.')
@option('--ignore_set', multiple=True, help='Exclude printing sets. Repeat for multiple sets.')
@option('--prefer_showcase', default=False, is_flag=True, show_default=True,
        help='Prefer fetching cards with showcase treatment.')
@option('--prefer_extra_art', default=False, is_flag=True, show_default=True,
        help='Prefer full art, borderless, or extended art.')
@option('--prefer_lang', multiple=True,
        type=Choice([lang.value for lang in ScryfallLanguage], case_sensitive=False),
        help='Preferred printed language code(s), in priority order. Falls back to English.')
@option('--prefer_ub', default=False, is_flag=True, show_default=True,
        help='Prefer Universe Beyond printings when available.')
@option('--ignore_ub', default=False, is_flag=True, show_default=True,
        help='Exclude Universe Beyond printings from consideration.')
@option('--tokens', default=False, is_flag=True, show_default=True,
        help='Fetch related tokens when fetching cards.')
def cli(deck_path, format, ignore_set_and_collector_number, prefer_older_sets,
        prefer_set, ignore_set, prefer_showcase, prefer_extra_art, prefer_lang,
        prefer_ub, ignore_ub, tokens):
    deck_format = MTGDeckFormats(format)
    options = ScryfallOptions(
        ignore_set_and_collector_number=ignore_set_and_collector_number,
        prefer_older_sets=prefer_older_sets,
        prefer_sets=tuple(value.lower() for value in prefer_set),
        ignore_sets=tuple(value.lower() for value in ignore_set),
        prefer_showcase=prefer_showcase,
        prefer_extra_art=prefer_extra_art,
        prefer_langs=tuple(ScryfallLanguage(value) for value in prefer_lang),
        prefer_ub=prefer_ub,
        ignore_ub=ignore_ub,
        tokens=tokens,
    )
    execute_plugin(MTGPlugin, deck_path, deck_format, options, runner=run)


def main():
    run_cli(cli)

if __name__ == '__main__':
    main()
