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
| `generate_readme_tables.py` | Maintainers | Print the size tables for README and Hugo docs |

Internal modules (not run directly): `utilities.py`, `enums.py`, `size_convert.py`, `page_manager.py`, `dxf_manager.py`.

## Development Setup

Python 3.12 or later is required.

```sh
python -m venv venv

# macOS/Linux
. venv/bin/activate

# Windows PowerShell
.\venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

## Running Tests

```sh
pip install pytest

# Tests that don't need network access
pytest -m "not integration and not slow"

# All tests
pytest
```

See `test/README.md` for more options.

## Sorting Imports

Imports are sorted with [isort](https://pycqa.github.io/isort/), using the settings in `pyproject.toml`. CI fails if any Python file in the repository is not sorted. Before you commit, sort the files you changed:

```sh
pip install isort
isort .
```

## Adding or Changing Card/Paper Sizes

All card and paper sizes, layouts, and registration mark settings are defined in `assets/layouts.json`. Edit that file first, then regenerate the downstream artifacts in order.

For a step-by-step guide to making a new cutting template, see [Create Templates](https://alan-cha.github.io/silhouette-card-maker/miscellaneous/template/) and the [`generate_dxf.py` docs](https://alan-cha.github.io/silhouette-card-maker/docs/advanced/generate_dxf/).

### 1. Edit `assets/layouts.json`

- `paper_sizes`: defines paper dimensions
- `card_sizes`: defines card dimensions
- `layouts`: defines which card/paper combinations exist for each variant (`default` and `borderless`), with their orientation, version, number of rows and columns, and registration mark settings
- `specialty_layouts`: fixed layouts used by `create_pdf.py --specialty`

To add a new card or paper size, you can use `generate_dxf.py single` with `--save` instead of editing the file by hand. It calculates the layout, adds it to `layouts.json`, and writes the DXF file:

```sh
python generate_dxf.py single cutting_templates/dxf/<paper size>-<card name>-v1.dxf --card_width <card width> --card_height <card height> --card_name <card name> --paper_size <paper size> --save
```

Bump the `version` field on any layout you change. The version is part of each template's file name (for example, `letter-standard-v6`), so a changed layout gets new DXF and `.studio3` files instead of overwriting the old ones. This is how `generate_dxf.py batch` and `dxf_to_studio3.py batch --new` find the templates to regenerate.

### 2. Regenerate DXF templates

Generate a DXF file for each layout that doesn't have one yet:

```sh
python generate_dxf.py batch
```

DXF files are not committed, so in a new copy of the repository this generates every layout. To regenerate all DXF files, even the ones that exist:

```sh
python generate_dxf.py batch --all
```

`batch --optimize` re-checks the orientation of every layout and bumps the version of any layout whose orientation, rows, or columns change. You usually don't need it to add a new size.

Batch output goes to `cutting_templates/dxf/` for default templates and
`cutting_templates/borderless/dxf/` for borderless templates. Keep the file names that `batch` uses (`<paper size>-<card size>-v<version>.dxf`, or `<paper size>-<card size>-borderless-v<version>.dxf` for borderless), because `dxf_to_studio3.py batch` reads them from these folders.

To see the available card and paper sizes:

```sh
python generate_dxf.py list
```

### 3. Convert DXF → `.studio3` (requires Silhouette Studio on Windows)

A pre-built calibration file is included at `assets/gui_coordinates.json`. It was recorded with Silhouette Studio 5.0.414ss on Windows, with a display scale of 100% and a display resolution of at least 1920×1080. If your setup matches, you can skip to converting templates below.

If the pre-built calibration doesn't work, run a calibration (one-time setup per machine/Studio version):

```sh
python dxf_to_studio3.py calibrate
```

Silhouette Studio will open and you'll be guided through hovering over each UI element and pressing Enter to record its position. Calibration is saved to `assets/gui_coordinates.json`.

Then convert the DXF files that don't have a `.studio3` file yet, which includes new layouts and layouts with a bumped version:

```sh
python dxf_to_studio3.py batch --unit mm --new
```

Or convert everything:

```sh
python dxf_to_studio3.py batch --unit mm
```

Use `--dry_run` to preview what would be converted without launching Silhouette Studio.

Output goes to `cutting_templates/` for default templates and `cutting_templates/borderless/` for borderless templates. Commit the new `.studio3` files.

### 4. Update the size tables

```sh
python generate_readme_tables.py
```

This prints the size tables to the console. It does not edit any files. Copy the tables into the "Supported Sizes" section of `README.md` and `hugo/content/_index.md`, and copy the borderless table into `hugo/content/miscellaneous/borderless.md`.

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

See any existing plugin in `plugins/` for the expected structure. Each plugin has:

- `fetch.py` — CLI entry point
- `deck_formats.py` — decklist format parsers
- A game-specific API client

When you add a plugin:

- Read decklists with `read_decklist()` and build image file names with `clean_file_name()`, both from `utilities.py`. A test in `test/test_utilities.py` fails if a plugin opens a file in text mode.
- Add tests in `test/test_<game>_plugin.py`. CI runs a plugin's tests when the plugin changes.
- Add a `README.md` in your plugin directory and a corresponding page in `hugo/content/plugins/`.
- Add the plugin to the "Plugins" section of `README.md`, to the plugin list in `hugo/content/plugins/_index.md`, and to the list of supported games in `AGENTS.md`.
