from os import path
from re import compile
from time import sleep
from typing import List, Optional

from requests import Response, Session
from requests.exceptions import HTTPError

from utilities import clean_file_name, guess_extension

session = Session()

LIMITLESS_TCG_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/{set_id}/{set_id}_{card_no}_R_EN_LG.png'
LIMITLESS_POCKET_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/pocket/{set_id}/{set_id}_{card_no}_EN_SM.webp'
# pokemontcg.io images CDN: serves card images as static files. If you know
# the set ID and card number, you can download the image directly in one
# request without querying an API.
POKEMONTCG_IMAGE_URL_TEMPLATE = 'https://images.pokemontcg.io/{set_id}/{card_no}_hires.png'
# TCGdex card API: free and needs no API key. Searches cards by name and returns
# image URLs. It replaces the pokemontcg.io search API, which no longer returns
# card data since the Pokemon TCG API became part of Scrydex.
TCGDEX_CARDS_URL = 'https://api.tcgdex.net/v2/en/cards'

# Static mapping from Limitless set codes to pokemontcg.io set IDs.
# The Limitless CDN only hosts images for HGSS-era sets (2010) and newer.
# Older sets use different set IDs on pokemontcg.io, so this mapping is needed
# to construct direct image URLs. This list is complete and will never need
# updating, since no new sets will be added to these older eras.
LIMITLESS_TO_POKEMONTCG_SET_ID = {
    # WotC era
    'BS': 'base1', 'JU': 'base2', 'FO': 'base3', 'BS2': 'base4',
    'TR': 'base5', 'G1': 'gym1', 'G2': 'gym2',
    'N1': 'neo1', 'N2': 'neo2', 'SI': 'si1', 'N3': 'neo3', 'N4': 'neo4',
    'LC': 'base6', 'E1': 'ecard1', 'E2': 'ecard2', 'E3': 'ecard3',
    'WP': 'basep', 'BG': 'bp',
    # EX era
    'RS': 'ex1', 'SS': 'ex2', 'DR': 'ex3', 'MA': 'ex4',
    'HL': 'ex5', 'RG': 'ex6', 'TRR': 'ex7', 'DX': 'ex8',
    'EM': 'ex9', 'UF': 'ex10', 'DS': 'ex11', 'LM': 'ex12',
    'HP': 'ex13', 'CG': 'ex14', 'DF': 'ex15', 'PK': 'ex16',
    'NP': 'np',
    'P1': 'pop1', 'P2': 'pop2', 'P3': 'pop3', 'P4': 'pop4', 'P5': 'pop5',
    # DP/Platinum era
    'DP': 'dp1', 'MT': 'dp2', 'SW': 'dp3', 'GE': 'dp4',
    'MD': 'dp5', 'LA': 'dp6', 'SF': 'dp7',
    'PL': 'pl1', 'RR': 'pl2', 'SV': 'pl3', 'AR': 'pl4',
    'RM': 'ru1',
    'P6': 'pop6', 'P7': 'pop7', 'P8': 'pop8', 'P9': 'pop9',
}

# Pokemon TCG Live names promo sets "PR-<era>". Limitless names them differently.
PTCGL_TO_LIMITLESS_SET_ID = {
    'PR-SV': 'SVP', 'PR-SW': 'SP', 'PR-SM': 'SMP', 'PR-XY': 'XYP',
    'PR-BLW': 'BWP', 'PR-HS': 'HSP', 'PR-DPP': 'DPP', 'PR-NP': 'NP',
    'PR-BS': 'WP',
}
LIMITLESS_PROMO_SET_IDS = set(PTCGL_TO_LIMITLESS_SET_ID.values())

# Splits a card number such as "SWSH063", "TG03" or "15A" into its letter
# prefix, its digits without leading zeros, and its letter suffix.
CARD_NUMBER_PATTERN = compile(r'^([A-Za-z]*)0*(\d+)([A-Za-z]*)$')

# Remembers which Limitless CDN ('tcg' or 'pocket') has served a set, so later
# cards from that set do not try the other CDN first.
limitless_set_sources = {}

def request(url: str, params: dict = None) -> Response:
    r = session.get(url, params=params, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.075)

    return r

def limitless_card_numbers(set_id: str, card_number: str) -> List[str]:
    """Card numbers to try on the Limitless CDN, most likely first.

    Limitless pads plain numbers to three digits ("47" -> "047"). Promo numbers
    lose their letter prefix ("SM60" -> "060"). Numbers in a set's subset, such
    as a Trainer Gallery, keep their prefix but lose leading zeros ("TG03" -> "TG3").
    """
    candidates = [card_number.zfill(3)]

    match = CARD_NUMBER_PATTERN.match(card_number)
    if match:
        prefix, digits, suffix = match.groups()
        if prefix and set_id in LIMITLESS_PROMO_SET_IDS:
            candidates.append(digits.zfill(3) + suffix)
        elif prefix:
            # Never drop the prefix here: "TG03" without it is another card in the set
            candidates.append(prefix + digits + suffix)
            candidates.append(prefix + digits.zfill(2) + suffix)

    return list(dict.fromkeys(candidates))

def normalize_card_number(card_number: str) -> str:
    match = CARD_NUMBER_PATTERN.match(card_number)
    if match:
        prefix, digits, suffix = match.groups()
        return f'{prefix}{digits}{suffix}'.upper()

    return card_number.upper()

def fetch_card_from_limitless(set_id: str, card_number: str) -> Optional[bytes]:
    known_source = limitless_set_sources.get(set_id)

    for source, template in (('tcg', LIMITLESS_TCG_URL_TEMPLATE), ('pocket', LIMITLESS_POCKET_URL_TEMPLATE)):
        if known_source is not None and known_source != source:
            continue

        for card_no in limitless_card_numbers(set_id, card_number):
            try:
                card_art = request(template.format(set_id=set_id, card_no=card_no)).content
            except HTTPError:
                continue

            limitless_set_sources[set_id] = source
            return card_art

    return None

def fetch_card_from_pokemontcg_cdn(set_id: str, card_number: str) -> Optional[bytes]:
    pokemontcg_set_id = LIMITLESS_TO_POKEMONTCG_SET_ID[set_id]
    try:
        return request(POKEMONTCG_IMAGE_URL_TEMPLATE.format(set_id=pokemontcg_set_id, card_no=card_number)).content
    except HTTPError:
        return None

def fetch_card_from_tcgdex(card_name: str, card_number: str) -> bytes:
    cards = request(TCGDEX_CARDS_URL, params={'name': f'eq:{card_name}'}).json()

    # The API's exact filter does not work on card numbers, so match them here
    wanted_number = normalize_card_number(card_number)
    matches = [
        card for card in cards
        if card.get('image') and normalize_card_number(card.get('localId', '')) == wanted_number
    ]
    if not matches:
        raise Exception(f'No results found on TCGdex for "{card_name}" number {card_number}')

    return request(f'{matches[0]["image"]}/high.png').content

def fetch_card(
    index: int,
    quantity: int,
    card_name: str,
    set_id: str,
    card_number: str,
    front_img_dir: str,
):
    set_id = PTCGL_TO_LIMITLESS_SET_ID.get(set_id.upper(), set_id)
    card_art = None

    # Older pre-HGSS sets are not on the Limitless CDN. Download them from the
    # pokemontcg.io images CDN.
    if set_id in LIMITLESS_TO_POKEMONTCG_SET_ID:
        card_art = fetch_card_from_pokemontcg_cdn(set_id, card_number)

    # Try the Limitless CDN for Pokemon TCG and Pokemon Pocket cards
    if card_art is None:
        card_art = fetch_card_from_limitless(set_id, card_number)

    # Fall back to searching TCGdex by name and number
    if card_art is None:
        try:
            card_art = fetch_card_from_tcgdex(card_name, card_number)
        except Exception as e:
            raise Exception(f'Failed to fetch card "{card_name}" (set: {set_id}, number: {card_number}): {e}')

    extension = guess_extension(card_art)

    for counter in range(quantity):
        image_path = path.join(front_img_dir, f'{str(index)}{clean_file_name(card_name)}{str(counter + 1)}{extension}')

        with open(image_path, 'wb') as f:
            f.write(card_art)

def get_handle_card(
    front_img_dir: str,
):
    def configured_fetch_card(index: int, card_name: str, set_id: str, card_number: str, quantity: int = 1):
        fetch_card(
            index,
            quantity,
            card_name,
            set_id,
            card_number,
            front_img_dir
        )

    return configured_fetch_card
