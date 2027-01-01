from pathlib import Path
from sys import path

if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parents[3]))

from plugins.abstraction_base.infrastructure.CommandLineAdapter import create_fetch_command, run_cli
from plugins.keyforge.bootstrap import KeyForgePlugin

cli = create_fetch_command(KeyForgePlugin)


def main():
    run_cli(cli)


if __name__ == '__main__':
    main()
