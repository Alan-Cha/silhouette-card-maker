# Cyberpunk 2077 Plugin

This plugin reads a decklist, fetches the card image from [Cyberpunk 2077 TCG](https://cyberpunktcg.com/cards), and puts the card images into the proper `game/` directories.

This plugin supports the `cyberpunktcg_url`, `melee`, and `text` formats. To learn more, see [here](#formats).

## Basic Instructions

Navigate to the [root directory](../..) as plugins are not meant to be run in the [plugin directory](.).

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here](../../README.md#basic-usage) for more information.

Put your decklist into a text file in [game/decklist](../game/decklist/). In this example, the filename is `deck.txt` and the decklist format is Melee.gg (`melee`).

Run the script.

```sh
python plugins/cyberpunk/application/fetch.py game/decklist/deck.txt melee
```

Now you can create the PDF using [`create_pdf.py`](../../README.md#create_pdfpy).

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {cyberpunktcg_url|melee|text}

Options:
  --help  Show this message and exit.
```

## Formats

### `cyberpunktcg_url`

Cyberpunk TCG URL format uses a deck URL from the [official deck builder](https://cyberpunktcg.com/decks?tab=community). Pass the deck's URL directly, using its actual deck ID.

```sh
python plugins/cyberpunk/application/fetch.py 'https://cyberpunktcg.com/decks/DECK_ID' cyberpunktcg_url
```

### `melee`

Melee format uses the Melee.gg deck format. Card numbers are not required. Subtitles are separated by a pipe.

```
MainDeck
2 6th Street Recruits
3 Adrenaline Converter
2 Arasaka Emergency Radioport
3 Bootleg Black Sapphire Show
1 Gorilla Arms
1 Heywood Ripperdoc
3 Johnny Silverhand | Never Stop Fighting
3 Mandibular Upgrade
3 Mantis Blades
2 Meredith Stout | Stone Cold Corpo
3 Rockn' Rockerboy
3 Safety Override
3 Satori | Sword of Saburo
3 Secondhand Bombus
2 Sketchy Ripper
3 Zetatech Faceplate

Legends
1 Adam Smasher | Ender of Legends
1 River Ward | Detective on the Hunt
1 Viktor Vektor | Sit Down and Relax

Sideboard
3 Detonate
1 Heywood Ripperdoc
3 Royce | Don't Call Me Simon
```

### `text`

Text format uses the text deck format exported by simulators, such as ChoomBattler and Cyberpunk-Tcg-Sim. Subtitles are separated by a colon. Color comments and section headings are ignored.

```
# YYR

// Legends (3)
1 Adam Smasher: Ender of Legends
1 River Ward: Detective on the Hunt
1 Viktor Vektor: Sit Down and Relax

// Units (16)
2 6th Street Recruits
1 Heywood Ripperdoc
3 Johnny Silverhand: Never Stop Fighting
2 Meredith Stout: Stone Cold Corpo
3 Rockn' Rockerboy
3 Secondhand Bombus
2 Sketchy Ripper

// Gears (18)
3 Adrenaline Converter
2 Arasaka Emergency Radioport
1 Gorilla Arms
3 Mandibular Upgrade
3 Mantis Blades
3 Satori: Sword of Saburo
3 Zetatech Faceplate

// Programs (6)
3 Bootleg Black Sapphire Show
3 Safety Override

// Sideboard (7)
3 Detonate
1 Heywood Ripperdoc
3 Royce: Don't Call Me Simon
```