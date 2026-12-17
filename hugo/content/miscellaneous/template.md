---
title: 'Create Templates'
weight: 10
---

This project already supports many [cutting templates]({{% ref "../docs/create.md#cli-options" %}}) but if you want to add your own, here's how.

## Instructions

{{% steps %}}

### Add your size and generate the DXF file

[`assets/layouts.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/layouts.json) is the source of truth for all card sizes, paper sizes, and layouts.

To check which sizes already exist, check the [supported sizes table]({{% ref "../_index.md#supported-sizes" %}}) or run `python generate_dxf.py list`.

[`generate_dxf.py single`]({{% ref "../docs/advanced/generate_dxf.md" %}}) generates a DXF file for one card size on one paper size. With `--save`, it also adds anything new to `layouts.json`: a new card size, a new paper size, and/or a new layout. For example, to add a layout with a new card size and a preexisting paper size, replace the placeholders.

```sh
python generate_dxf.py single cutting_templates/dxf/<paper size>-<card name>-v<version>.dxf --card_width <card width> --card_height <card height> --card_name <card name> --paper_size <paper size> --save
```

This generates the DXF file at `cutting_templates/dxf/<paper size>-<card name>-v<version>.dxf`, and saves any new card or paper size and the new layout to `layouts.json`.

Note the layout's page `orientation` and registration mark `length`, which will be in the output message and stored in `layouts.json`. The following steps use them if you convert the template manually or one file at a time.

### Convert the DXF to a `.studio3` template

You can convert one DXF file manually in Silhouette Studio, or let [`dxf_to_studio3.py`]({{% ref "../docs/advanced/dxf_to_studio3.md" %}}) convert one file or all new files automatically. The automatic conversion only works on Windows.

{{< tabs >}}

{{< tab name="Manual single" >}}

1. **Set the DXF import preference**

    Open **Edit > Preferences** (`Ctrl+K`). Click the **Import** tab. Find the **DXF Open** dropdown and set it to **As-is**. Click **OK**.

    This makes sure that the DXF dimensions are kept exactly as drawn when you import the file.

2. **Open the DXF file**

    Press `Ctrl+O`. Open your DXF file from `cutting_templates/dxf/`.

3. **Set up the page**

    Click the **Page Setup** icon in the left sidebar.

    - Make sure that **Constrain Media to Cutting Mat** is checked.
    - Set the **Cutting Mat** dropdown:
      - Paper with a longer side of 12in or less → **12" × 12"**
      - Larger paper → **12" × 24"**
    - Set the **Media Size** dropdown to the same size as the cutting mat.
    - Click the portrait or landscape button to match the layout's `orientation` in `layouts.json`.
    - Enter the media **width** and **height** of your paper. In portrait, the width is the shorter side.

4. **Center the cutting paths**

    Press `Ctrl+A` to select all, then `Ctrl+G` to group. Click the **Transform** icon in the left sidebar, then click **Center to Page**. Then press `Ctrl+A` and `Ctrl+Shift+G` to ungroup.

5. **Flip the cutting paths**

    Press `Ctrl+A` to select all. Right-click a cutting path and click **Flip Vertically**.

    The card shapes are symmetric, so the cut lines stay in the same place. The flip corrects how Silhouette Studio mirrors image fills in these shapes, so that your template matches the templates that `dxf_to_studio3.py` makes.

6. **Set the registration marks**

    Click the **Print & Cut** icon in the left sidebar. Enable the **registration marks** checkbox. Use the same registration marks that [`create_pdf.py`]({{% ref "../docs/create.md" %}}) prints:

    - **Length**: The layout's registration `length` in `layouts.json`. If it's over 20mm, Silhouette Studio uses its maximum of 20mm.
    - **Thickness**: 1mm, the maximum.
    - **Inset**: 10mm, the minimum.

7. **Save as `.studio3`**

    Press `Ctrl+Shift+S` to save the file to `cutting_templates/`.

{{< /tab >}}

{{< tab name="Automatic single (Windows)" >}}

> [!IMPORTANT]
> `dxf_to_studio3.py` controls the mouse and keyboard in Silhouette Studio, and clicks on saved positions recorded in `assets/gui_coordinates.json` at a display scale of 100% and a display resolution of 1920×1080.
>
> If the script clicks on the wrong places, you need to [calibrate]({{% ref "../docs/advanced/dxf_to_studio3.md#check-the-calibration" %}}) and record new positions.

1. **Run the script**

    ```sh
    python dxf_to_studio3.py single <DXF file> <template file> --unit mm --paper_size <paper size> --orientation <orientation> --registration --reg_length <registration length> --reg_thickness 1 --reg_inset 10
    ```

    Replace the placeholders:

    - `<DXF file>`: The DXF file from [Add your size and generate the DXF file](#add-your-size-and-generate-the-dxf-file)
    - `<template file>`: The `.studio3` file to save the template to. Save it in `cutting_templates/`, with the same name as the DXF file.
    - `<paper size>`, `<orientation>`, and `<registration length>`: The values from [Add your size and generate the DXF file](#add-your-size-and-generate-the-dxf-file).

    Keep the other options as they are, and make sure that Silhouette Studio is set to millimeters.

2. **Wait for the conversion**

    The script opens Silhouette Studio and does the steps from the **Manual single** tab. Don't use the mouse or keyboard while it runs. To stop it, move the mouse to the top-left corner of the screen.

    When it's done, the template is saved to `<template file>`.

{{< /tab >}}

{{< tab name="Automatic batch (Windows)" >}}

> [!IMPORTANT]
> `dxf_to_studio3.py` controls the mouse and keyboard in Silhouette Studio, and clicks on saved positions recorded in `assets/gui_coordinates.json` at a display scale of 100% and a display resolution of 1920×1080.
>
> If the script clicks on the wrong places, you need to [calibrate]({{% ref "../docs/advanced/dxf_to_studio3.md#check-the-calibration" %}}) and record new positions.

1. **Run the script**

    ```sh
    python dxf_to_studio3.py batch --unit mm --new
    ```

    This converts every DXF file that doesn't have a `.studio3` file yet. It reads each layout from `layouts.json`, so you don't need to give it any layout values. Make sure that Silhouette Studio is set to millimeters. To see which files it would convert first, add `--dry_run`.

2. **Wait for the conversion**

    The script opens Silhouette Studio and does the steps from the **Manual single** tab for each file. Don't use the mouse or keyboard while it runs. To stop it, move the mouse to the top-left corner of the screen.

    When it's done, the templates are saved in `cutting_templates/`, with the same names as the DXF files.

{{< /tab >}}

{{< /tabs >}}

### Share your template

Make a pull request to share your cutting template with the rest of the world! Include your changes to `layouts.json` and the new `.studio3` files. The DXF files are not part of the repository, so you don't need to include them.

{{% /steps %}}
