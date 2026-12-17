---
title: 'dxf_to_studio3.py'
weight: 5
---

`dxf_to_studio3.py` converts DXF cutting paths into Silhouette Studio `.studio3` cutting templates. It controls the mouse and keyboard to do the steps in Silhouette Studio that you would otherwise do manually. To learn how it fits into making a new cutting template, see [Create Templates]({{% ref "../../miscellaneous/template.md" %}}).

> [!IMPORTANT]
> `dxf_to_studio3.py` only works on Windows, and it needs Silhouette Studio. By default, it starts Silhouette Studio from `C:\Program Files\Silhouette America\Silhouette Studio\Silhouette Studio.exe`. If yours is somewhere else, use the `--studio_path` option.

## Basic Usage

{{% steps %}}

### Set up the Python environment

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here]({{% ref "../create.md#basic-usage" %}}) for more information.

### Check the calibration

`dxf_to_studio3.py` controls the mouse and keyboard in Silhouette Studio, and clicks on saved positions recorded in [`assets/gui_coordinates.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/gui_coordinates.json) at a display scale of 100% and a display resolution of 1920×1080.

If the script clicks on the wrong places, you need to calibrate and record new positions.

To calibrate, run the following.

```sh
python dxf_to_studio3.py calibrate
```

The command starts Silhouette Studio in a 1920×1080 window and asks which version of Silhouette Studio you are using. Then it goes through each button and field that the script uses, one at a time. For each one:

1. Read the description. If it mentions a panel or a menu, open it.
2. Hover the mouse over the button or field.
3. Press Enter to record its position.

To skip an element and keep its saved position, type `s` and press Enter. To go back to the previous element, type `b` and press Enter. To stop, press `Ctrl+C`. You can then choose to save the positions that you recorded so far.

The positions are saved to `assets/gui_coordinates.json`, relative to the top-left corner of the Silhouette Studio window.

### Convert the DXF files

{{< tabs >}}

{{< tab name="All new files" >}}

```sh
python dxf_to_studio3.py batch --unit mm --new
```

The `batch` command converts the DXF files in `cutting_templates/dxf/` and `cutting_templates/borderless/dxf/`. With `--new`, it only converts the files that don't have a `.studio3` file yet. It reads the layout of each file from `layouts.json`, so you don't need to give it any layout values.

Each template is saved with the same name as its DXF file, in `cutting_templates/` (default layouts) or `cutting_templates/borderless/` (borderless layouts).

To see which files would be converted, without starting Silhouette Studio, add `--dry_run`.

{{< /tab >}}

{{< tab name="One file" >}}

```sh
python dxf_to_studio3.py single <DXF file> <template file> --unit mm --paper_size <paper size> --orientation <orientation> --registration --reg_length <registration length> --reg_thickness 1 --reg_inset 10
```

The `single` command converts `<DXF file>` and saves the template to `<template file>`.

The `single` command doesn't read the layout from `layouts.json`, so replace these placeholders with the values from your layout:

- `<paper size>`: The paper size, for example `letter`
- `<orientation>`: The layout's `orientation`, `landscape` or `portrait`
- `<registration length>`: The layout's registration `length` in millimeters, for example `8.04`. If it's over 20mm, Silhouette Studio uses its maximum of 20mm, which is also the longest mark that `create_pdf.py` prints.

`generate_dxf.py` saved these values in `layouts.json` when it added the layout.

Keep the other options as they are:

- `--unit mm`: All values are in millimeters. Silhouette Studio must also be set to millimeters.
- `--registration`: Adds registration marks to the template.
- `--reg_thickness 1` and `--reg_inset 10`: The thickness and inset of the registration marks that `create_pdf.py` prints.

For example, for standard cards on letter paper:

```sh
python dxf_to_studio3.py single cutting_templates/dxf/letter-standard-v6.dxf cutting_templates/letter-standard-v6.studio3 --unit mm --paper_size letter --orientation landscape --registration --reg_length 8.04 --reg_thickness 1 --reg_inset 10
```

{{< /tab >}}

{{< /tabs >}}

While the script runs, don't use the mouse or keyboard, because the script uses them to control Silhouette Studio. To stop the script, move the mouse to the top-left corner of the screen. The script stops before its next mouse or keyboard action.

{{% /steps %}}

## CLI Options

```
Usage: dxf_to_studio3.py [OPTIONS] COMMAND [ARGS]...

  Convert DXF files to Silhouette Studio .studio3 format with full automation.

Options:
  --help  Show this message and exit.

Commands:
  batch      Batch convert all DXF files in cutting_templates/ to .studio3...
  calibrate  Interactively calibrate UI element coordinates.
  single     Convert a single DXF file to .studio3 with paper size setup...
```

### single

```
Usage: dxf_to_studio3.py single [OPTIONS] INPUT_FILE OUTPUT_FILE

  Convert a single DXF file to .studio3 with paper size setup and registration
  marks.

Options:
  --paper_size [letter|legal|tabloid|a4|a3|arch_b|ansi_a|ansi_b]
                                  Paper size (from layouts.json).  [default:
                                  letter]
  --orientation [portrait|landscape]
                                  Paper orientation.  [default: landscape]
  --no_center                     Don't center paths to page.
  --registration                  Enable registration marks.
  --borderless                    Borderless template. Enlarges the page by 13mm
                                  in width and height, so the minimum
                                  registration mark inset becomes 3.5mm on the
                                  paper.
  --unit [mm|in]                  Unit for the page size and registration mark
                                  values. Must match the unit setting in
                                  Silhouette Studio.  [required]
  --reg_length FLOAT              Registration mark length. 0 = minimum allowed
                                  by Silhouette Studio.  [default: 0]
  --reg_thickness FLOAT           Registration mark thickness. 0 = minimum
                                  allowed by Silhouette Studio.  [default: 0]
  --reg_inset FLOAT               Registration mark inset. 0 = minimum allowed
                                  by Silhouette Studio.  [default: 0]
  --action_delay FLOAT            Delay between UI actions (seconds).  [default:
                                  1.0]
  --calibration_path PATH         Path to calibration JSON.
  --studio_path TEXT              Path to Silhouette Studio executable.
                                  [default: C:\Program Files\Silhouette
                                  America\Silhouette Studio\Silhouette
                                  Studio.exe]
  --help                          Show this message and exit.
```

### batch

```
Usage: dxf_to_studio3.py batch [OPTIONS]

  Batch convert all DXF files in cutting_templates/ to .studio3 with
  registration marks.

Options:
  --unit [mm|in]           Unit for the page size and registration mark values.
                           Must match the unit setting in Silhouette Studio.
                           [required]
  --studio_path TEXT       Path to Silhouette Studio executable.  [default:
                           C:\Program Files\Silhouette America\Silhouette
                           Studio\Silhouette Studio.exe]
  --action_delay FLOAT     Delay between UI actions (seconds).  [default: 1.0]
  --calibration_path PATH  Path to calibration JSON.
  --new                    Only convert layouts whose .studio3 file is missing
                           (based on layouts.json versions).
  --dry_run                List files that would be converted without running
                           Silhouette Studio.
  --help                   Show this message and exit.
```

### calibrate

```
Usage: dxf_to_studio3.py calibrate [OPTIONS]

  Interactively calibrate UI element coordinates.

  Starts Silhouette Studio at a fixed window size, then prompts you to hover
  over each UI element and press Enter to record its position.

  Saves window-relative coordinates to assets/gui_coordinates.json.

Options:
  --studio_path TEXT  Path to Silhouette Studio executable.  [default:
                      C:\Program Files\Silhouette America\Silhouette
                      Studio\Silhouette Studio.exe]
  --help              Show this message and exit.
```
