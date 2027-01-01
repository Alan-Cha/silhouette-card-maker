from pathlib import Path
from sys import path

if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parents[3]))

from click import Choice, command, option

from plugins.abstraction_base.infrastructure.CommandLineAdapter import execute_plugin, fetch_arguments, run_cli
from plugins.lotr_lcg.bootstrap import LotRDeckFormats, LotRPlugin
from plugins.lotr_lcg.domain.ScenarioMode import ScenarioMode


@command()
@fetch_arguments(LotRDeckFormats)
@option('--scenario_mode', default=ScenarioMode.NORMAL.value,
        type=Choice([mode.value for mode in ScenarioMode], case_sensitive=False),
        show_default=True, help='Encounter card counts to use when fetching scenarios.')
def cli(deck_path, format, scenario_mode):
    execute_plugin(LotRPlugin, deck_path, LotRDeckFormats(format), ScenarioMode(scenario_mode))


def main():
    run_cli(cli)


if __name__ == '__main__':
    main()
