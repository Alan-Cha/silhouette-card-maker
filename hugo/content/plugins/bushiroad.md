---
title: 'Bushiroad'
weight: 27
---

This plugin reads deck codes, automatically retrieves the decklist and fetches card art from Bushiroad, and puts them in the proper `game/` directories.

This plugin supports decklist exports from [Bushiroad Deck Log](https://decklog-en.bushiroad.com/) and [Bushiroad Deck Log (Japanese)](https://decklog.bushiroad.com/) for Cardfight Vanguard, Shadowverse: Evolve, Weiss Schwarz, Godzilla, and hololive. To learn more, see [here](#formats).

## Basic Instructions

{{% steps %}}

### Open a terminal in the root directory

Navigate to the root directory as plugins are not meant to be run in the plugins directory.

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

### Set up the Python environment

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here]({{% ref "../docs/create/#basic-usage" %}}) for more information.

### Add your decklist

Put your decklist into a text file in `game/decklist`. In this example, the filename is `deck.txt` and the decklist format is Bushiroad Deck Log (`bushiroad`).

### Run the script

Run the script.

```sh
python plugins/bushiroad/fetch.py game/decklist/deck.txt bushiroad_url
```

### Create the PDF

Now you can create the PDF using [`create_pdf.py`]({{% ref "../docs/create" %}}).

{{% /steps %}}

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {bushiroad_url}

Options:
  --help  Show this message and exit.
```

## Formats

### `bushiroad_url`

Bushiroad Deck Log URL format.

```
https://decklog-en.bushiroad.com/view/1HF6L
```

Japanese Deck Log URLs are also supported. Note that the same deck code refers to different decks on the English and Japanese sites, so use the full URL. Bare deck codes are skipped rather than guessed.

```
https://decklog.bushiroad.com/view/1HF6L
```

Image filenames keep the card name, including Japanese text (for example, `1妖魔忍竜・黄昏 ハンゾウ1.png`). Only the characters that Windows does not allow in filenames (`< > : " / \ | ? *`) are removed.

You can also use a Bushiroad Deck Log URL directly in the command line.

```sh
python plugins/bushiroad/fetch.py https://decklog-en.bushiroad.com/view/5ZJ74 bushiroad_url
```