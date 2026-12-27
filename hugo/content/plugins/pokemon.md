---
title: 'Pokemon'
weight: 2
---

This plugin reads a decklist, automatically fetches card art from [Limitless](https://limitlesstcg.com/) or [PokemonCard](https://pokemoncard.io/) and puts them in the proper `game/` directories.

This plugin supports decklist exports from [Limitless](https://limitlesstcg.com/) for both Pokemon TCG and Pokemon Pocket, and Tabletop Simulator exports from [PokemonCard](https://pokemoncard.io/). To learn more, see [here](#formats).

## Basic Instructions

{{% steps %}}

### Open a terminal in the root directory

Navigate to the root directory as plugins are not meant to be run in the plugin directory.

If you're on macOS or Linux, open **Terminal**. If you're on Windows, open **PowerShell**.

### Set up the Python environment

Create and start your virtual Python environment and install Python dependencies if you have not done so already. See [here]({{% ref "../docs/create/#basic-usage" %}}) for more information.

### Add your decklist

Put your decklist into a text file in `game/decklist`. In this example, the filename is `deck.txt` and the decklist format is Limitless (`limitless`).

### Run the script

Run the script.

```sh
python plugins/pokemon/fetch.py game/decklist/deck.txt limitless
```

### Create the PDF

Now you can create the PDF using [`create_pdf.py`]({{% ref "../docs/create" %}}).

{{% /steps %}}

## CLI Options

```
Usage: fetch.py [OPTIONS] DECK_PATH {limitless|pokemoncardio_tts}

Options:
  --help  Show this message and exit.
```

## Formats

### `limitless`

[Limitless](https://limitlesstcg.com) format.

```
Pokémon: 13
3 Charcadet SSP 32
1 Charcadet PAR 26
3 Ceruledge ex SSP 36
2 Solrock MEG 75
2 Lunatone MEG 74
1 Squawkabilly ex PAL 169
1 Fezandipiti ex SFA 38

Trainer: 27
3 Carmine TWM 145
3 Boss's Orders MEG 114
2 Professor's Research JTG 155
1 Briar SCR 132
1 Professor Turo's Scenario PAR 171
4 Ultra Ball MEG 131
4 Nest Ball SVI 181
3 Night Stretcher SFA 61
2 Earthen Vessel PAR 163
2 Fighting Gong MEG 116
1 Pal Pad SVI 182
1 Jamming Tower TWM 153

Energy: 20
10 Fighting Energy SVE 22
6 Fire Energy SVE 18
2 Jet Energy PAL 190
1 Mist Energy TEF 161
1 Legacy Energy TWM 167
```

### `pokemoncardio_tts`

Tabletop Simulator export from [PokemonCard](https://pokemoncard.io/). On a deck's export page, choose the **TTS (Tabletop Simulator)** option. Card images are fetched from PokemonCard.

```
["Exported from https://pokemoncard.io","sv8pt5-4","sv8pt5-4","sv8pt5-71","sv8pt5-71","sv8pt5-71","sv8pt5-71","sv8pt5-72","sv8pt5-72","sv8pt5-72","sv8pt5-72","sv6-130","sv6-130","sv6-130","sv6pt5-38","me3-62","me2-14","sv8pt5-44","sv8pt5-44","sv5-144","sv5-144","sv5-144","sv5-144","me3-71","me3-71","me3-71","me3-71","sv6pt5-61","sv6pt5-61","me2pt5-198","me2pt5-198","me2pt5-198","me2pt5-198","me1-131","me1-131","me1-131","me1-131","sv6-165","me1-127","me2pt5-210","me2pt5-183","me2pt5-183","me2pt5-183","sv7-133","sv7-133","sv7-133","me2-87","me3-76","me1-119","me1-119","me1-119","me1-119","sv6pt5-98","sv6pt5-98","sv6pt5-98","sv3-230","sv3-230","sv3-230","sv3pt5-207","sv3pt5-207","sv3pt5-207"]
```
