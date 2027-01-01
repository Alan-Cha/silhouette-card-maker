from pathlib import Path
from sys import path

# Preserve direct script execution as well as module imports.
if __name__ == '__main__':
    path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent))

from plugins.abstraction_base.infrastructure.CommandLineAdapter import create_fetch_command, run_cli
from plugins.echoes_of_astra.bootstrap import EchoesOfAstraPlugin

cli = create_fetch_command(EchoesOfAstraPlugin)


def main():
    run_cli(cli)


if __name__ == '__main__':
    main()
