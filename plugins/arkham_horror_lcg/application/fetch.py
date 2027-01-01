from pathlib import Path
from sys import path

if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parents[3]))

from plugins.abstraction_base.infrastructure.CommandLineAdapter import create_fetch_command, run_cli
from plugins.arkham_horror_lcg.bootstrap import ArkhamHorrorPlugin

cli = create_fetch_command(ArkhamHorrorPlugin)


def main():
    run_cli(cli)


if __name__ == '__main__':
    main()
