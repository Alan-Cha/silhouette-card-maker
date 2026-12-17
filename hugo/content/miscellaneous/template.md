---
title: 'Create Templates'
weight: 10
---

This project already supports many [cutting templates]({{% ref "../docs/create.md#cli-options" %}}) but if you'd like to add your own, here's how.

Before a cutting template can be used, its card size, paper size, and layout must exist in [`assets/layouts.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/layouts.json). This is the source of truth for all card and paper sizes — `create_pdf.py` reads it to place registration marks and lay out the card grid, so a template without a matching entry won't work.

To see the card and paper sizes that already exist, run the following.

```sh
python generate_dxf.py list
```

## Instructions

{{% steps %}}

### Add your size to `layouts.json`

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

You can edit the JSON manually, but it is easier to let `generate_dxf.py` do it. Use the `single` command with the `--save` option, and it calculates the layout and adds the new entries for you.

To add a new card size, use the `--card_width`, `--card_height`, and `--card_name` options. For example, to add a 2.5in × 4in card on letter paper:

```sh
python generate_dxf.py single output.dxf --card_width 2.5in --card_height 4in --card_name my_card --paper_size letter --save
```

To add a new paper size, use the `--paper_width`, `--paper_height`, and `--paper_name` options. `--paper_width` is the shorter side and `--paper_height` is the longer side. For example, to add A5 paper for standard cards:

```sh
python generate_dxf.py single output.dxf --card_size standard --paper_width 148mm --paper_height 210mm --paper_name a5 --save
```

Both metric (`mm`) and imperial (`in`) units are accepted.

Each command saves one layout: one card size on one paper size. To also save the borderless layout, run the command again with `--variant borderless`. To support more paper sizes, run the command again with each `--paper_size`.

The command also writes a DXF file to `output.dxf`. You don't need it, because the next step writes the DXF files with the names that the project uses.

### Generate the DXF files

Use the `batch` command to generate a DXF file for each layout that doesn't have one yet.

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

The DXF files are written to:
- `cutting_templates/dxf/` - Default layouts with the standard 10mm registration mark inset
- `cutting_templates/borderless/dxf/` - Borderless layouts with a 3.5mm registration mark inset for tighter spacing

The file names have the format `<paper size>-<card size>-v<version>.dxf`, for example `letter-my_card-v1.dxf`. Borderless file names have `-borderless` before the version, for example `letter-my_card-borderless-v1.dxf`.

### Convert the DXF to a `.studio3` template

You can convert the DXF files in Silhouette Studio manually, or let `dxf_to_studio3.py` do it automatically. The automatic conversion only works on Windows.

{{< tabs >}}

{{< tab name="Manual" >}}

1. **Set the DXF import preference**

    Open **Edit > Preferences** (`Ctrl+K`). Click the **Import** tab. Find the **DXF Open** dropdown and set it to **As-is**. Click **OK**.

    This makes sure that the DXF dimensions are kept exactly as drawn when you import the file.

2. **Open the DXF file**

    Press `Ctrl+O`. Open your DXF file from `cutting_templates/dxf/`, or from `cutting_templates/borderless/dxf/` for a borderless template.

3. **Set up the page**

    Click the **Page Setup** icon in the left sidebar.

    - Make sure that **Constrain Media to Cutting Mat** is checked.
    - Set the **Cutting Mat** dropdown:
      - Paper with a longer side of 12in or less → **12" × 12"**
      - Larger paper → **12" × 24"**
    - Set the **Media Size** dropdown to the same size as the cutting mat.
    - Click the portrait or landscape button to match the layout's `orientation` in `layouts.json`.
    - For a borderless template on the 12" × 12" mat, uncheck **Constrain Media to Cutting Mat**.
    - Enter the media **width** and **height** of your paper. In portrait, the width is the shorter side. For a borderless template, add 13mm to both the width and the height. See [Borderless Templates]({{% ref "borderless.md" %}}) to learn why.

4. **Center the cutting paths**

    Press `Ctrl+A` to select all, then `Ctrl+G` to group. Click the **Transform** icon in the left sidebar, then click **Center to Page**. Then press `Ctrl+A` and `Ctrl+Shift+G` to ungroup.

5. **Flip the cutting paths**

    Press `Ctrl+A` to select all. Right-click a cutting path and click **Flip Vertically**.

    The card shapes are symmetric, so the cut lines stay in the same place. The flip corrects how Silhouette Studio mirrors image fills in these shapes, so that your template matches the templates that `dxf_to_studio3.py` makes.

6. **Set the registration marks**

    Click the **Print & Cut** icon in the left sidebar. Enable the **registration marks** checkbox. Use the same registration marks that `create_pdf.py` prints:

    - **Length**: The layout's registration `length` in `layouts.json`. `create_pdf.py` prints marks that are at most 20mm long, so use 20mm if the value is larger.
    - **Thickness**: 1mm
    - **Inset**: 10mm, the minimum. For a borderless template, the larger page from step 3 makes this a 3.5mm inset on your paper.

    If Silhouette Studio is set to inches, convert these values (1in = 25.4mm).

7. **Save as `.studio3`**

    Press `Ctrl+Shift+S`. Save the file to `cutting_templates/`, or to `cutting_templates/borderless/` for a borderless template. Use the same name as the DXF file with a `.studio3` extension, for example `letter-my_card-v1.studio3`.

{{< /tab >}}

{{< tab name="Automatic (Windows only)" >}}

> [!IMPORTANT]
> `dxf_to_studio3.py` controls the mouse and keyboard in Silhouette Studio, and it clicks each button at a saved position on the screen. The saved positions in [`assets/gui_coordinates.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/gui_coordinates.json) were recorded with Silhouette Studio 5.0.402ss on Windows, with a display scale of 100% and a display resolution of at least 1920×1080. If your setup is different, or the script clicks in the wrong places, calibrate it first.

`dxf_to_studio3.py` does the steps from the **Manual** tab for you.

**Calibrate**

Only do this if your setup is different from the setup in the callout above.

```sh
python dxf_to_studio3.py calibrate
```

Silhouette Studio opens and guides you through each UI element. Hover over the element and press Enter to record its position. The calibration is saved to `assets/gui_coordinates.json`.

**Convert the new templates**

```sh
python dxf_to_studio3.py batch --unit mm --new
```

The `batch` command converts the DXF files in `cutting_templates/dxf/` and `cutting_templates/borderless/dxf/`. For each file, it uses `layouts.json` to set the page size, the orientation, and the registration marks.

- `--unit` (required): `mm` or `in`. The script types page sizes and registration mark sizes into Silhouette Studio in this unit, so it must match the unit that Silhouette Studio is set to.
- `--new`: Only convert DXF files that don't have a `.studio3` file yet. Without this option, all DXF files are converted.
- `--dry_run`: Show the files that would be converted, without starting Silhouette Studio.

Don't use the mouse or keyboard while the conversion runs. To stop it, move the mouse to the top-left corner of the screen.

The `.studio3` files are written to `cutting_templates/` (default layouts) and `cutting_templates/borderless/` (borderless layouts).

**Convert a single file**

To convert one DXF file, use the `single` command. This example uses the values for standard cards on letter paper, in millimeters (`--unit mm`). `8.04` is the registration `length` of the `letter` and `standard` layout in `layouts.json`.

```sh
python dxf_to_studio3.py single input.dxf output.studio3 --unit mm --paper_size letter --orientation landscape --registration --reg_length 8.04 --reg_thickness 1 --reg_inset 10
```

Unlike `batch`, the `single` command only reads the paper size from `layouts.json`. Give it the orientation and the registration marks yourself, with the same values as in the **Manual** tab.

- `--unit` (required): `mm` or `in`, the unit for the page size and the registration mark values. It must match the unit that Silhouette Studio is set to.
- `--paper_size`: Paper size from `layouts.json` (default: `letter`)
- `--orientation`: `landscape` or `portrait` (default: `landscape`)
- `--registration`: Turn on registration marks in the template and set their size. Without this option, the script doesn't change the registration mark settings, so the template has no registration marks.
- `--reg_length`, `--reg_thickness`, `--reg_inset`: Registration mark dimensions in the specified unit (default: `0`, the minimum that Silhouette Studio allows)

The `single` command doesn't enlarge the page for borderless templates, so use the `batch` command for those.

{{< /tab >}}

{{< /tabs >}}

### Share your template

Make a pull request to share your cutting template with the rest of the world! Include your changes to `layouts.json` and the new `.studio3` files. The DXF files are not part of the repository, so you don't need to include them.

{{% /steps %}}
