"""Compatibility entry point; the plugin's implementation lives in application/."""
from pathlib import Path
from sys import path

path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from plugins.mtg.application.fetch import cli, main


if __name__ == '__main__':
    main()
