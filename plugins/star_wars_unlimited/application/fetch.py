from pathlib import Path
from sys import path

# Preserve direct script execution as well as module imports.
if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from plugins.abstraction_base.infrastructure.CommandLineAdapter import create_fetch_command, run_cli
from plugins.star_wars_unlimited.bootstrap import StarWarsUnlimitedPlugin

cli = create_fetch_command(StarWarsUnlimitedPlugin)


def main():
    run_cli(cli)


if __name__ == '__main__':
    main()
