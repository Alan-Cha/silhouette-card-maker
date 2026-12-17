---
title: 'generate_dxf.py'
weight: 1
---

`generate_dxf.py` generates the DXF cutting paths for cutting templates from [`assets/layouts.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/layouts.json). It can also add new card sizes, paper sizes, and layouts to `layouts.json`. To learn how it fits into making a new cutting template, see [Create Templates]({{% ref "../../miscellaneous/template.md" %}}).

## Basic Usage

{{% steps %}}

### Set up the Python environment

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here]({{% ref "../create.md#basic-usage" %}}) for more information.

### List the existing sizes

```sh
python generate_dxf.py list
```

This lists the card sizes and paper sizes in `layouts.json`, with their dimensions and aliases.

### Add a layout

`layouts.json` has three sections:

- `card_sizes`: The width and height of each card. A card can also have a corner `radius`. The default is `3mm`.
- `paper_sizes`: The width and height of each paper. Paper is stored in landscape, so the `width` is the longer side.
- `layouts`: One entry for each paper size and card size, for each variant (`default` and `borderless`). An entry has the page orientation, the template version, the number of rows and columns, and the registration mark length.

```json
{
    "card_sizes": {
        "domino": {
            "width": "1.75in",
            "height": "3.5in"
        }
    },
    "paper_sizes": {
        "letter": {
            "width": "11in",
            "height": "8.5in"
        }
    },
    "layouts": {
        "letter": {
            "domino": {
                "default": {
                    "orientation": "landscape",
                    "version": 3,
                    "num_rows": 2,
                    "num_cols": 5,
                    "registration": {
                        "length": "14.82mm"
                    }
                }
            }
        }
    }
}
```

You can edit the JSON manually, but it is easier to use the `single` command with the `--save` option. It calculates the layout, adds the new entries for you, and writes the DXF file for the layout.

To add a new card size, use the `--card_width`, `--card_height`, and `--card_name` options.

```sh
python generate_dxf.py single cutting_templates/dxf/<paper size>-<card name>-v1.dxf --card_width <card width> --card_height <card height> --card_name <card name> --paper_size <paper size> --save
```

To add a new paper size, use the `--paper_width`, `--paper_height`, and `--paper_name` options. `<paper width>` is the shorter side and `<paper height>` is the longer side.

```sh
python generate_dxf.py single cutting_templates/dxf/<paper name>-<card size>-v1.dxf --card_size <card size> --paper_width <paper width> --paper_height <paper height> --paper_name <paper name> --save
```

Both metric (`mm`) and imperial (`in`) units are accepted.

The first argument is the DXF file to write. The project's DXF files use this folder and file name format:

- `cutting_templates/dxf/<paper size>-<card size>-v<version>.dxf` - Default layouts with the standard 10mm registration mark inset
- `cutting_templates/borderless/dxf/<paper size>-<card size>-borderless-v<version>.dxf` - Borderless layouts with a 3.5mm registration mark inset for tighter spacing

It's best practice to follow this naming convention. [`dxf_to_studio3.py batch`]({{% ref "dxf_to_studio3.md" %}}) finds the layout of each DXF file from its name. For a file with any other name, it uses letter paper, landscape, and the minimum registration mark length, even if they don't match the layout.

Each command saves one layout: one card size on one paper size. To also save the borderless layout, run the command again with `--variant borderless`. To support more paper sizes, run the command again with each `--paper_size`.

### Generate the DXF files for existing layouts

Use the `batch` command to generate a DXF file for each layout in `layouts.json` that doesn't have one yet. The DXF files are not part of the repository, so in a new copy of the repository, this generates the DXF files for every layout.

```sh
python generate_dxf.py batch
```

To regenerate the DXF files for all layouts, use `--all`.

```sh
python generate_dxf.py batch --all
```

To find the orientation that fits the most cards on each sheet, use `--optimize`. This option checks every layout, not only yours. When a layout's orientation, rows, or columns change, its version goes up. You usually don't need this option to add a new size.

```sh
python generate_dxf.py batch --optimize
```

The DXF files use the folders and file names from [Add a layout](#add-a-layout), for example `cutting_templates/dxf/letter-standard-v6.dxf` and `cutting_templates/borderless/dxf/letter-standard-borderless-v2.dxf`.

{{% /steps %}}

## CLI Options

```
Usage: generate_dxf.py [OPTIONS] COMMAND [ARGS]...

  Generate DXF cutting templates from layouts.json.

Options:
  --help  Show this message and exit.

Commands:
  batch   Batch generate DXF files to cutting_templates/ directory...
  list    List available card and paper sizes.
  single  Generate a single DXF file with full control over output path.
```

### list

```
Usage: generate_dxf.py list [OPTIONS]

  List available card and paper sizes.

Options:
  --help  Show this message and exit.
```

### batch

```
Usage: generate_dxf.py batch [OPTIONS]

  Batch generate DXF files to cutting_templates/ directory structure.

  By default, generates only missing templates. Use --all to regenerate
  everything, or --optimize to re-optimize orientations for all layouts.

Options:
  --all       Regenerate all DXF files for every paper/card/variant
              combination.
  --optimize  Generate DXF files for all combinations, optimizing orientation
              for maximum cards.
  --help      Show this message and exit.
```

### single

```
Usage: generate_dxf.py single [OPTIONS] OUTPUT_FILE

  Generate a single DXF file with full control over output path.

Options:
  --card_size [standard|poker|bridge|american_mini|bridge_square|business|catan|credit|domino|domino_square|euro_business|euro_mini|euro_poker|japanese|jumbo|micro|mini|mini_american|mini_euro|photo|standard_double|tarot|70mm_square]
                                  Card size. Cannot be combined with
                                  --card_height/--card_width.
  --paper_size [letter|legal|tabloid|a4|a3|arch_b|ansi_a|ansi_b]
                                  Paper size. Cannot be combined with
                                  --paper_height/--paper_width.
  --card_height TEXT              Card length (height) as a size string (e.g.
                                  '88mm', '3.5in'). Requires --card_width.
                                  Cannot be combined with --card_size.
  --card_width TEXT               Card width as a size string (e.g. '63mm',
                                  '2.5in'). Requires --card_height. Cannot be
                                  combined with --card_size.
  --card_radius TEXT              Card corner radius as a size string (e.g.
                                  '3mm'). Overrides the default radius for the
                                  card size. Defaults to 3mm when using
                                  --card_height/--card_width.
  --card_name TEXT                Override the card label used for the output
                                  filename and --save.
  --paper_height TEXT             Paper length (longer dimension) as a size
                                  string (e.g. '11in', '297mm'). Requires
                                  --paper_width. Cannot be combined with
                                  --paper_size.
  --paper_width TEXT              Paper width (shorter dimension) as a size
                                  string (e.g. '8.5in', '210mm'). Requires
                                  --paper_height. Cannot be combined with
                                  --paper_size.
  --paper_name TEXT               Override the paper label used for the output
                                  filename and --save.
  --variant [default|borderless]  Template variant.  [default: default]
  --orientation [optimize|landscape|portrait]
                                  Page orientation: optimize (auto-select),
                                  landscape, or portrait.  [default: optimize]
  --save                          Save new card/paper sizes and layout
                                  combination to assets/layouts.json.
  --help                          Show this message and exit.
```
