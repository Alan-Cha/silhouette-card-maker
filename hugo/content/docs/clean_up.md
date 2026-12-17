---
title: 'clean_up.py'
weight: 7
---

`clean_up.py` deletes all images from `game/front/` and `game/double_sided/`, leaving the directories empty and ready for a new batch of cards.

## Basic Usage

{{% steps %}}

### Open a terminal in the root directory

Navigate to the root directory, which is the directory that contains the `game/` directory.

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

### Run the script

```sh
python clean_up.py
```

> [!WARNING]
> `clean_up.py` deletes all files and folders in `game/front/` and `game/double_sided/`, not only images. The `EMPTY.md` files stay. The deleted files are not moved to the trash, so you can't get them back. `game/back/`, `game/decklist/`, and `game/output/` don't change.

{{% /steps %}}
