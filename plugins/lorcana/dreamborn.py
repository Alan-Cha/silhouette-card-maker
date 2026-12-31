import os
import re
import time
from io import BytesIO
from typing import List, Optional, Tuple

import requests
from PIL import Image

from plugins.lorcana.common import DreambornLanguage
from utilities import clean_file_name, guess_extension

DREAMBORN_CARDS_URL = 'https://dreamborn.ink/api/v2/cards'
DREAMBORN_IMAGE_URL_TEMPLATE = 'https://cdn.dreamborn.ink/images/{lang}/cards/{card_id}'

# Request timeout in seconds
REQUEST_TIMEOUT = 30

# Rate limiting sleep in seconds
# Dreamborn does not publish a rate limit, so sleep for 75 ms, the same as for Lorcast
RATE_LIMIT_SLEEP = 0.075

session = requests.Session()

def request_dreamborn(
    url: str,
    params: Optional[dict] = None,
) -> requests.Response:
    r = session.get(url, params = params, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'}, timeout = REQUEST_TIMEOUT)

    # Check for 2XX response code
    r.raise_for_status()

    time.sleep(RATE_LIMIT_SLEEP)

    return r

def split_name_and_title(name: str) -> List[Tuple[str, str]]:
    # Dreamborn searches by a card's name and title separately, but decklists
    # join them with " - " or ", " (e.g. "Diablo - Obedient Raven" or
    # "Elsa, Spirit of Winter"). No card name or title contains " - ", so it
    # always marks the split. Some names contain ", " (e.g. "Fix-It Felix, Jr."
    # or "Besties, Assemble!"), so return every way to split on it, including
    # not splitting at all.
    if ' - ' in name:
        card_name, title = name.split(' - ', 1)
        return [(card_name, title)]

    parts = name.split(', ')
    splits = [(', '.join(parts[:i]), ', '.join(parts[i:])) for i in range(1, len(parts))]
    return splits + [(name, '')]

def search_printings(name: str) -> List[dict]:
    matches = []
    for card_name, title in split_name_and_title(name):
        # Dreamborn ignores case, spaces, and punctuation when it matches names
        params = {'name': card_name}
        if title:
            params['title'] = title

        printings = request_dreamborn(DREAMBORN_CARDS_URL, params).json()
        if printings:
            matches.append(printings)

    if not matches:
        raise ValueError(f'No card named "{name}" found on Dreamborn')

    if len(matches) > 1:
        raise ValueError(f'"{name}" matches more than one card on Dreamborn. Use " - " between the card name and title.')

    return matches[0]

def is_printing_in_set(printing: dict, set_code: str, collector_number: Optional[str]) -> bool:
    # Dreamborn numbers a promo printing with its promo set (e.g. "15/P2") and
    # a normal printing with its collector number only (e.g. "207"), under a
    # zero-padded set ID (e.g. "001").
    number = printing['number']
    if set_code.isdigit():
        if '/' in number or printing['setId'] != f'{int(set_code):03d}':
            return False
        printing_number = number
    else:
        printing_number, _, printing_set_code = number.partition('/')
        if printing_set_code.upper() != set_code.upper():
            return False

    return collector_number is None or printing_number.lstrip('0') == collector_number.lstrip('0')

def select_printing(name: str, variant: Optional[str], printings: List[dict]) -> dict:
    if variant is None:
        return printings[0]

    if variant.startswith('set:'):
        # A specific print marker (e.g. "set:P2 cn:15") built by deck_formats.py
        set_code, collector_number = re.fullmatch(r'set:(\w+)(?: cn:(\d+))?', variant).groups()
        matches = [p for p in printings if is_printing_in_set(p, set_code, collector_number)]
    else:
        matches = [p for p in printings if p['rarity'] == variant]

    if not matches:
        raise ValueError(f'No printing of "{name}" matches "{variant}" on Dreamborn')

    return matches[0]

def fetch_image(card_id: str, card_language: str, prefer_langs: List[DreambornLanguage]) -> bytes:
    langs_to_try = list(dict.fromkeys([*prefer_langs, DreambornLanguage.ENGLISH]))

    for i, lang in enumerate(langs_to_try):
        try:
            card_art = request_dreamborn(DREAMBORN_IMAGE_URL_TEMPLATE.format(lang = lang.value, card_id = card_id)).content
        except requests.exceptions.HTTPError as e:
            if e.response is None or e.response.status_code != 404:
                raise
            if i < len(langs_to_try) - 1:
                print(f'Language "{lang.value}" not available for Dreamborn card {card_id}, falling back to "{langs_to_try[i + 1].value}".')
            continue

        # Check that the response is an image now, so a bad response fails here
        # instead of when the PDF is made
        Image.open(BytesIO(card_art)).load()
        return card_art

    tried = ', '.join(f'"{lang.value}"' for lang in langs_to_try)
    raise ValueError(f'Dreamborn card {card_id} has no image in {tried}. Its language on Dreamborn is "{card_language}".')

def fetch_card(
    index: int,
    quantity: int,
    name: str,
    variant: Optional[str],
    prefer_langs: List[DreambornLanguage],
    front_img_dir: str,
):
    # Remove the characters that file names cannot contain
    clean_card_name = clean_file_name(name)

    printing = select_printing(name, variant, search_printings(name))
    card_art = fetch_image(printing['id'], printing['language'], prefer_langs)

    # Save the image as is, in the format that Dreamborn sends (WebP)
    extension = guess_extension(card_art)
    for counter in range(quantity):
        image_path = os.path.join(front_img_dir, f'{str(index)}{clean_card_name}{str(counter + 1)}{extension}')

        with open(image_path, 'wb') as f:
            f.write(card_art)

def get_handle_card(
    prefer_langs: List[DreambornLanguage],
    front_img_dir: str,
):
    def configured_fetch_card(index: int, name: str, variant: Optional[str], quantity: int = 1):
        fetch_card(
            index,
            quantity,
            name,
            variant,
            prefer_langs,
            front_img_dir,
        )

    return configured_fetch_card
