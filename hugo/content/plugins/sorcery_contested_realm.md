---
title: 'Sorcery: Contested Realm'
weight: 105
---

This plugin reads a decklist, automatically fetches card art from [sorcerytcg.com](https://sorcerytcg.com/) (formerly [Curiosa](https://curiosa.io/)) and puts them in the proper `game/` directories.

This plugin supports deck URLs from [sorcerytcg.com](https://sorcerytcg.com/) and [Curiosa](https://curiosa.io/). To learn more, see [here](#formats).

## Basic Instructions

{{% steps %}}

### Open a terminal in the root directory

Navigate to the root directory as plugins are not meant to be run in the plugin directory.

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

### Set up the Python environment

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here]({{% ref "../docs/create/#basic-usage" %}}) for more information.

### Add your decklist

Put your decklist into a text file in `game/decklist`. In this example, the filename is `deck.txt` and the decklist format is a deck URL (`curiosa_url`).

### Run the script

Run the script.

```sh
python plugins/sorcery_contested_realm/fetch.py game/decklist/deck.txt curiosa_url
```

### Create the PDF

Now you can create the PDF using [`create_pdf.py`]({{% ref "../docs/create" %}}).

> [!TIP]
> Sorcery uses two card backs: one for spellbook cards and one for Sites (atlas cards). The plugin fetches only the front images. Put the card back you need in `game/back/` before you create your PDF.

{{% /steps %}}

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {curiosa_url}

Options:
  --help  Show this message and exit.
```

## Formats

### `curiosa_url`

Curiosa URL format uses the full URL of a public deck from [sorcerytcg.com](https://sorcerytcg.com/). Curiosa deck URLs still work, because Curiosa moved to sorcerytcg.com and kept its deck IDs.

```
https://sorcerytcg.com/decks/cme5x329q00k9jo04ouuycsek
https://curiosa.io/decks/cme5x329q00k9jo04ouuycsek
```

You can also use the URL directly in the command line. Note the single quotes around the URL.

```sh
python plugins/sorcery_contested_realm/fetch.py 'https://sorcerytcg.com/decks/cme5x329q00k9jo04ouuycsek' curiosa_url
```
