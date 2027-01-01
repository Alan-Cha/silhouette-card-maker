# Arkham Horror: The Card Game Plugin

This plugin reads a decklist, automatically fetches card art from [ArkhamDB](https://arkhamdb.com/) and puts them in the proper `game/` directories.

This plugin supports the **ArkhamDB JSON** decklist export and **ArkhamDB deck URLs**. To learn more, see [here](#formats).

## Basic Instructions

Navigate to the [root directory](../..) as plugins are not meant to be run in the [plugin directory](.).

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here](../../README.md#basic-usage) for more information.

Export your deck from [ArkhamDB](https://arkhamdb.com) (**Export JSON** on any deck page) and save it into [game/decklist](../game/decklist/). In this example, the filename is `deck.json` and the decklist format is ArkhamDB JSON (`arkhamdb_json`).

Run the script.

```sh
python plugins/arkham_horror_lcg/application/fetch.py game/decklist/deck.json arkhamdb_json
```

Now you can create the PDF using [`create_pdf.py`](../../README.md#create_pdfpy).

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {arkhamdb_json|arkhamdb_url}

Options:
  --help  Show this message and exit.
```

### Examples

Use an ArkhamDB deck link saved into a text file instead of an exported JSON file.

```sh
python plugins/arkham_horror_lcg/application/fetch.py game/decklist/deck.txt arkhamdb_url
```

You can also use the URL directly in the command line. Note the single quotes around the URL.

```sh
python plugins/arkham_horror_lcg/application/fetch.py 'https://arkhamdb.com/deck/view/12345' arkhamdb_url
```

## Formats

### `arkhamdb_json`

[ArkhamDB](https://arkhamdb.com) deck export format. Export from any deck page using **Export JSON**.

```json
{
  "investigator_code": "01001",
  "slots": {
    "01006": 1,
    "01016": 1,
    "01086": 2
  }
}
```

[Arkham.Build](https://arkham.build) decks export to this same `investigator_code`/`slots` shape, so its **Export JSON** output works here too.

### `arkhamdb_url`

ArkhamDB URL format uses the full URL of a deck or published decklist from [ArkhamDB](https://arkhamdb.com).

```
https://arkhamdb.com/deck/view/12345
https://arkhamdb.com/decklist/view/12345
```

For `deck/view/` URLs, the deck owner must allow public access to the deck.
Published `decklist/view/` URLs use the published decklist endpoint instead.
IDs for the two endpoints are not interchangeable.

If ArkhamDB returns HTML, an empty response or malformed JSON, the importer
reports the HTTP status, content type, redirect count and final URL rather
than an unexplained JSON decoding error. Check whether the API URL
(`https://arkhamdb.com/api/public/deck/12345.json` in the example) returns
JSON without signing in. If the deck is private or the API is unavailable,
use the site's **Export JSON** option and the `arkhamdb_json` format instead.
