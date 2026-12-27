# Contributing to Silhouette Card Maker

Thank you for contributing! This document explains the project structure and maintainer workflows so you know which scripts to run when making changes.

## Scripts at a Glance

| Script | Who runs it | Purpose |
|--------|-------------|---------|
| `create_pdf.py` | Users | Generate a print-ready PDF |
| `offset_pdf.py` | Users | Apply printer offset to a PDF |
| `clean_up.py` | Users | Clear `game/front/` and `game/double_sided/` |
| `generate_dxf.py` | Maintainers | Regenerate DXF cutting templates |
| `generate_calibration.py` | Maintainers | Regenerate calibration PDFs |
| `dxf_to_studio3.py` | Maintainers | Convert DXF → `.studio3` (Silhouette Studio) |
| `generate_readme_tables.py` | Maintainers | Regenerate size tables in README and Hugo docs |

Internal modules (not run directly): `utilities.py`, `enums.py`, `size_convert.py`, `page_manager.py`, `dxf_manager.py`.

## Development Setup

```sh
python -m venv venv

# macOS/Linux
. venv/bin/activate

# Windows PowerShell
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Adding or Changing Card/Paper Sizes

All card and paper sizes, layouts, and registration mark settings are defined in `assets/layouts.json`. Edit that file first, then regenerate the downstream artifacts in order.

### 1. Edit `assets/layouts.json`

- `paper_sizes`: defines paper dimensions
- `card_sizes`: defines card dimensions
- `layouts`: defines which card/paper combinations exist, their orientation, card grid positions, and registration mark limits

Bump the `version` field on any layout you change — this is used by `dxf_to_studio3.py batch --new` to detect which `.studio3` files need regenerating.

### 2. Regenerate DXF templates

```sh
python generate_dxf.py --all
```

Or for a specific combination:

```sh
python generate_dxf.py --paper_size letter --card_size poker
```

Output goes to `cutting_templates/dxf/`.

### 3. Convert DXF → `.studio3` (requires Silhouette Studio on Windows)

A pre-built calibration file is included at `assets/gui_coordinates.json`, tested on Silhouette Studio 5.0.402ss on Windows with a display scale of 100% and a display resolution of at least 1920×1080. If your setup matches, you can skip to converting templates below.

If the pre-built calibration doesn't work, run a calibration (one-time setup per machine/Studio version):

```sh
python dxf_to_studio3.py calibrate
```

Silhouette Studio will open and you'll be guided through hovering over each UI element and pressing Enter to record its position. Calibration is saved to `assets/gui_coordinates.json`.

Then convert all new/changed templates:

```sh
python dxf_to_studio3.py batch --unit mm --new
```

Or convert everything:

```sh
python dxf_to_studio3.py batch --unit mm
```

Use `--dry_run` to preview what would be converted without launching Silhouette Studio.

Output goes to `cutting_templates/`.

### 4. Regenerate README tables

```sh
python generate_readme_tables.py
```

This updates the card/paper size tables in `README.md` and the corresponding Hugo content.

### 5. Regenerate calibration PDFs (if paper sizes changed)

```sh
python generate_calibration.py
```

Output goes to `calibration/`.

## Documentation

The `README.md` and the Hugo documentation site (`hugo/`) must be kept in sync. See `AGENTS.md` for the mapping between README sections and Hugo content files.

To preview the Hugo site locally, first initialize the Git submodules (required for the Hextra theme):

```sh
git submodule update --init --recursive
```

Then start the Hugo server:

```sh
cd hugo
hugo server
```

## Adding a Plugin

Use an existing plugin as a model. [`plugins/arkham_horror_lcg/`](plugins/arkham_horror_lcg/) is a small example that uses a JSON API. A plugin is named after the game, in snake case, such as `star_wars_unlimited`. In this section, `<game>` is that name.

`test/test_plugin_structure.py` checks some of these items: the required files, the documentation entries, absolute imports, card names in file names, and the parts of the test file. Reviewers check the rest.

### Files

- `plugins/<game>/fetch.py`: the Click CLI. It takes `DECK_PATH` and `FORMAT` arguments and calls `configure_console_encoding()`, `ensure_directory()`, and `read_decklist()` from `utilities.py`.
- `plugins/<game>/deck_formats.py`: a `DeckFormat` enum and a parser for each decklist format.
- `plugins/<game>/<source>.py`: the client for the card database or website, named after it, such as `scryfall.py`.
- `plugins/<game>/README.md`: written like the other plugin READMEs, with Basic Instructions, CLI Options, and an example of each format.

### Code

- Plugin modules import each other with absolute imports, such as `from plugins.<game>.api import ...`, not relative imports.
- Imports are sorted with isort. Run `pip install isort`, then `isort <file>` on each Python file you add or change. CI checks the Python files that a pull request changes.
- Send requests through one helper function that sets a `user-agent` header, calls `raise_for_status()`, and waits between requests, such as `sleep(0.1)`. Use a longer wait if the site asks for one.
- Check that an image response has an `image/` content type before you save it. Some sites answer a missing image with an HTML page.
- Name image files `{index}{card name}{copy number}{extension}`, such as `3Lightning Bolt1.png`. The index is the line's position in the decklist.
  - Pass card names through `clean_file_name()` from `utilities.py`. Do not remove spaces, punctuation, or accents.
  - If the source has no card name, the card code can take the place of the name.
  - Do not add separators such as `_` between the parts of the name.
- Save the back of a double-sided card in `game/double_sided/` with the same file name as its front, so that `create_pdf.py` pairs them.
- Make the printed card match the real card. If a landscape card image must be rotated to portrait, rotate it in the direction that puts its front and back in the same orientation as the real card. The direction differs between games, so check it against real cards instead of copying another plugin.
- When a card fails, print the error, continue with the next card, and print a summary of the failed lines at the end, as the other parsers do.

### Tests

- `test/test_<game>_plugin.py`, laid out like the other plugin tests:
  - A test class for each decklist format, using sample decklist text.
  - Tests for the client that mock the network.
  - Unit tests that run without the network.
  - A `TestFullFetchWorkflow` class with at least one test marked `@pytest.mark.integration` that fetches a real decklist.
- Add the plugin to `PLUGINS` in `test/test_plugin_fetch_smoke.py`.
- Run `pytest test/test_<game>_plugin.py test/test_plugin_structure.py test/test_plugin_fetch_smoke.py`, including the integration tests, before you open the pull request.

### Documentation

- A Hugo page at `hugo/content/plugins/<game>.md`, with the same content as the plugin README.
- An entry in each plugin list, in the same order as the other entries:
  - the Plugins section of `README.md`
  - the Plugins section of `hugo/content/docs/create.md`
  - `hugo/content/plugins/_index.md`
- The game in the list of supported games in `AGENTS.md`.
- New words, such as game and site names, in `.cspell.json`.
