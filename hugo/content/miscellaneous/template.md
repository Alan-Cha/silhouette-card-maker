---
title: 'Create Templates'
weight: 10
---

This project already supports many [cutting templates]({{% ref "../docs/create.md#cli-options" %}}) but if you'd like to add your own, here's how.

Before a cutting template can be used, its card size, paper size, and layout must exist in [`assets/layouts.json`](https://github.com/Alan-Cha/silhouette-card-maker/blob/main/assets/layouts.json). This is the source of truth for all card and paper sizes — `create_pdf.py` reads it to place registration marks and lay out the card grid, so a template without a matching entry won't work.

This guide uses [`generate_dxf.py`]({{% ref "../docs/advanced/generate_dxf.md" %}}) and [`dxf_to_studio3.py`]({{% ref "../docs/advanced/dxf_to_studio3.md" %}}). See their pages for more details and all of their options.

## Instructions

{{% steps %}}

### Add your size to `layouts.json`

To check which sizes already exist, run `python generate_dxf.py list`.

Use `generate_dxf.py` to add your card size and its layout to `layouts.json`. Replace the placeholders with the size of your card, a name for it, and the paper size.

```sh
python generate_dxf.py single output.dxf --card_width <card width> --card_height <card height> --card_name <card name> --paper_size <paper size> --save
```

For example, to add a 2.5in × 4.5in card on letter paper:

```sh
python generate_dxf.py single output.dxf --card_width 2.5in --card_height 4.5in --card_name my_card --paper_size letter --save
```

`generate_dxf.py` calculates the layout and saves it in `layouts.json`, with the page `orientation` and the registration mark `length`. For this card, they are `portrait` and `13.46mm`. You need them if you convert the template manually or one file at a time.

To add a new paper size or a borderless layout, see [Add a layout]({{% ref "../docs/advanced/generate_dxf.md#add-a-layout" %}}).

### Generate the DXF files

```sh
python generate_dxf.py batch
```

This generates a DXF file for each layout that doesn't have one yet. For the example, it writes `cutting_templates/dxf/letter-my_card-v1.dxf`. Borderless DXF files go to `cutting_templates/borderless/dxf/`.

### Convert the DXF to a `.studio3` template

You can convert one DXF file manually in Silhouette Studio, or let `dxf_to_studio3.py` convert one file or all new files automatically. The automatic conversion only works on Windows.

{{< tabs >}}

{{< tab name="Manual single" >}}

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

    - `<DXF file>`: The DXF file from step 2
    - `<template file>`: Where to save the template, in `cutting_templates/` with the same name as the DXF file
    - `<paper size>`, `<orientation>`, and `<registration length>`: The values from step 1

    Keep the other options as they are, and make sure that Silhouette Studio is set to millimeters. To learn what each option does, see [Convert the DXF files]({{% ref "../docs/advanced/dxf_to_studio3.md#convert-the-dxf-files" %}}).

    For example, for the card from step 1:

    ```sh
    python dxf_to_studio3.py single cutting_templates/dxf/letter-my_card-v1.dxf cutting_templates/letter-my_card-v1.studio3 --unit mm --paper_size letter --orientation portrait --registration --reg_length 13.46 --reg_thickness 1 --reg_inset 10
    ```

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

    When it's done, the templates are saved in `cutting_templates/` and `cutting_templates/borderless/`, with the same names as the DXF files. For the example, the template is `cutting_templates/letter-my_card-v1.studio3`.

{{< /tab >}}

{{< /tabs >}}

### Share your template

Make a pull request to share your cutting template with the rest of the world! Include your changes to `layouts.json` and the new `.studio3` files. The DXF files are not part of the repository, so you don't need to include them.

{{% /steps %}}
