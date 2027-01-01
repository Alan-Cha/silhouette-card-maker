from asyncio import run

from click import Choice, argument, command, option

from plugins.abstraction_base.infrastructure.PluginRegistrationPort import PluginRegistrationLike

from plugins.abstraction_base.infrastructure import CommandLineEncoder
from plugins.abstraction_base.infrastructure.DecklistReader import validate_decklist_source


def execute_plugin(plugin_factory: PluginRegistrationLike, deck_path, deck_format, *args, runner=run, **kwargs):
    """Validate the source before instantiating a plugin and creating caches."""
    if not validate_decklist_source(
        deck_path, allow_inline=plugin_factory.supports_inline(deck_format),
    ):
        print(f'{deck_path} is not a valid file.')
        return
    plugin = plugin_factory(deck_format, *args, **kwargs)
    runner(plugin.run(deck_path))


def fetch_arguments(format_enum):
    def decorate(callback):
        callback = argument('format', type=Choice(
            [item.value for item in format_enum], case_sensitive=False))(callback)
        return argument('deck_path')(callback)
    return decorate


def create_fetch_command(plugin_class: PluginRegistrationLike):
    formats = plugin_class.deck_format_enum
    if formats is None:
        raise ValueError("A CLI registration requires a format enum")

    if plugin_class.image_source_enum is not None:
        sources = plugin_class.image_source_enum
        default_source = plugin_class.default_image_source
        if default_source is None or not isinstance(default_source, sources):
            raise ValueError("A CLI registration requires a valid default image source")

        @command()
        @fetch_arguments(formats)
        @option('--source', default=default_source.value,
                type=Choice([item.value for item in sources], case_sensitive=False),
                show_default=True, help='The desired image source.')
        def cli(deck_path, format, source):
            execute_plugin(plugin_class, deck_path, formats(format), sources(source))

        return cli

    @command()
    @fetch_arguments(formats)
    def cli(deck_path, format):
        execute_plugin(plugin_class, deck_path, formats(format))

    return cli


def run_cli(cli):
    CommandLineEncoder.configure_console_encoding()
    cli()
