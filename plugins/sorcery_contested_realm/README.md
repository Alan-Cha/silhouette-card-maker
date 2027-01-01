# Sorcery: Contested Realm Plugin

This plugin reads a decklist, automatically fetches card art from [Sorcery TCG](https://sorcerytcg.com/) and puts them in the proper `game/` directories.

This plugin supports decklist exports from [Sorcery TCG](https://sorcerytcg.com/). To learn more, see [here](#formats).

## Basic Instructions

Navigate to the [root directory](../..) as plugins are not meant to be run in the [plugin directory](.).

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here](../../README.md#basic-usage) for more information.

Put your decklist into a text file in [game/decklist](../game/decklist/). In this example, the filename is `deck.txt` and the decklist format is Sorcery TCG (`sorcerytcg_url`).

Run the script.

```sh
python plugins/sorcery_contested_realm/application/fetch.py game/decklist/deck.txt curiosa_url
```

Now you can create the PDF using [`create_pdf.py`](../../README.md#create_pdfpy).

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {sorcerytcg_url}

Options:
  --help  Show this message and exit.
```

## Formats

### `sorcerytcg_url`

Sorcery TCG URL format uses the full URL of a deck from [Sorcery TCG](https://sorcerytcg.com).

```
https://sorcerytcg.com/decks/cmpyo4pzc00m904ldp3y4a5tg
```

You can also use the URL directly in the command line. Note the single quotes around the URL.

```sh
python plugins/sorcery_contested_realm/application/fetch.py https://sorcerytcg.com/decks/cmpyo4pzc00m904ldp3y4a5tg sorcerytcg_url
```