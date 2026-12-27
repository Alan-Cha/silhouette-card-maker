"""Download Pokemon card images for cards in a Limitless decklist export.

Unlike most plugins, this plugin uses several image sources, because no single
source has every card:

1. The pokemontcg.io images CDN, for sets released before HeartGold &
   SoulSilver (2010) and for the Diamond & Pearl promos. The Limitless CDN does
   not host images for these sets. They are listed in
   LIMITLESS_TO_POKEMONTCG_SET_ID.
2. The Limitless CDN, for all other sets. It has one folder for Pokemon TCG
   cards and one for Pokemon TCG Pocket cards.
3. The TCGdex API, which searches by card name and number. Every set on
   limitlesstcg.com is covered by source 1 or 2, so this source is only for
   cards that they miss, such as cards with a mistyped or unknown set code, or
   cards from a new set before Limitless uploads its images.

Before using sources 1 and 2, the plugin converts the set code and card number
back to the ones that Limitless uses. The Limitless export writes some cards
the way Pokemon TCG Live (PTCGL) imports them, which differs from the way
Limitless names its image files. See limitless_card_id().
"""

from os import path
from re import compile
from time import sleep
from typing import List, Optional, Tuple

from requests import Response, Session
from requests.exceptions import HTTPError

from utilities import clean_file_name, guess_extension

session = Session()

LIMITLESS_TCG_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/{set_id}/{set_id}_{card_no}_R_EN_LG.png'
LIMITLESS_POCKET_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/pocket/{set_id}/{set_id}_{card_no}_EN_SM.webp'
# pokemontcg.io images CDN: serves card images as static files. If you know
# the set ID and card number, you can download the image directly in one
# request without querying an API. The pokemontcg.io search API no longer
# returns card data since the Pokemon TCG API became part of Scrydex, but this
# CDN still works.
POKEMONTCG_IMAGE_URL_TEMPLATE = 'https://images.pokemontcg.io/{set_id}/{card_no}_hires.png'
# TCGdex card API: free and needs no API key. Searches cards by name and returns
# image URLs.
TCGDEX_CARDS_URL = 'https://api.tcgdex.net/v2/en/cards'

# Static mapping from Limitless set codes to pokemontcg.io set IDs, for every
# set on limitlesstcg.com that the Limitless CDN does not host: all sets before
# HeartGold & SoulSilver (2010), and the Diamond & Pearl promos. This list is
# complete and will never need updating, since no new sets will be added to
# these older eras.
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
    'RM': 'ru1', 'DPP': 'dpp',
    'P6': 'pop6', 'P7': 'pop7', 'P8': 'pop8', 'P9': 'pop9',
}
# pokemontcg.io names the Diamond & Pearl promos "DP01", where Limitless uses "1"
POKEMONTCG_NUMBER_PREFIX = {'DPP': 'DP'}

# The tables below undo the changes that the Limitless decklist export makes
# for Pokemon TCG Live. They copy the tables in the export code on
# limitlesstcg.com (decklist-*.js), so a change there may need a change here.
#
# They need almost no maintenance. New sets need no entries, because the
# export writes a regular set with the same set code that Limitless uses in its
# image file names, such as "ASC 12" for ASC_012. Only these cards are changed:
# - Promos (PTCGL_TO_LIMITLESS_SET_ID): the only table that may grow.
# - Older basic energy and shiny vault cards: only in finished sets.
# - Gallery cards: matched by a pattern, which also covers future sets.

# The export writes these promo sets with Pokemon TCG Live set codes. If
# Pokemon TCG Live adds a promo set, Limitless may add it to its export, and it
# should be added here too. Until then, TCGdex finds those cards by name. The
# export writes newer promo sets, such as Mega Evolution promos ("MEP 1"), with
# the Limitless set code, which needs no entry.
PTCGL_TO_LIMITLESS_SET_ID = {'PR-SW': 'SP', 'PR-SV': 'SVP'}

# The export writes basic energy from these sets as "Energy <ID>". Limitless
# numbers them by energy type letter, such as "SUM R" for Fire Energy.
# These sets are complete, and newer basic energy has its own set code, such as
# "SVE 2", which the export does not change. So this table will not change.
PTCGL_ENERGY_ID_TO_LIMITLESS_CARD = {
    energy_id: (set_id, letter)
    for set_id, first_id in (('SUM', 18), ('TEU', 27), ('SSH', 36), ('BRS', 45))
    for energy_id, letter in enumerate('GRWLPFDMY', start=first_id)
}

# The export writes shiny vault cards as numbers after the main set: Hidden
# Fates "SV49" becomes "HIF 118". Only these two sets have a shiny vault, and
# both are complete, so this table will not change.
SHINY_VAULT_NUMBER_OFFSET = {'HIF': 69, 'SHF': 73}

# The export writes gallery cards with the subset in the set code: Brilliant
# Stars "TG3" becomes "BRS-TG 3". This is a pattern, not a list of sets, so it
# also covers galleries in future sets.
GALLERY_SET_ID_PATTERN = compile(r'^(\w+)-(RC|TG|GG)$')

# Limitless promo sets whose card numbers have a letter prefix that the
# Limitless CDN leaves out, such as "SM60" in "SMP_060".
LIMITLESS_PROMO_SET_IDS = {'SVP', 'SP', 'SMP', 'XYP', 'BWP', 'HSP'}

# Splits a card number such as "SWSH063", "TG03" or "15A" into its letter
# prefix, its digits without leading zeros, and its letter suffix.
CARD_NUMBER_PATTERN = compile(r'^([A-Za-z]*)0*(\d+)([A-Za-z]*)$')

# Remembers which Limitless CDN folder ('tcg' or 'pocket') has served a set, so
# later cards from that set do not try the other folder first.
limitless_set_sources = {}

def request(url: str, params: dict = None) -> Response:
    r = session.get(url, params=params, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.075)

    return r

def limitless_card_id(set_id: str, card_number: str) -> Tuple[str, str]:
    """Convert a set code and card number from a decklist to Limitless's own.

    This undoes the Pokemon TCG Live changes that the Limitless export makes.
    Other cards are returned unchanged.
    """
    upper_set_id = set_id.upper()

    if upper_set_id in PTCGL_TO_LIMITLESS_SET_ID:
        return PTCGL_TO_LIMITLESS_SET_ID[upper_set_id], card_number

    if upper_set_id == 'ENERGY' and card_number.isdigit():
        energy = PTCGL_ENERGY_ID_TO_LIMITLESS_CARD.get(int(card_number))
        if energy is not None:
            return energy

    gallery = GALLERY_SET_ID_PATTERN.match(upper_set_id)
    if gallery:
        return gallery.group(1), f'{gallery.group(2)}{card_number}'

    offset = SHINY_VAULT_NUMBER_OFFSET.get(upper_set_id)
    if offset is not None and card_number.isdigit() and int(card_number) > offset:
        return upper_set_id, f'SV{int(card_number) - offset}'

    return set_id, card_number

def limitless_card_numbers(set_id: str, card_number: str) -> List[str]:
    """Card numbers to try on the Limitless CDN, most likely first.

    Limitless pads plain numbers to three digits ("47" -> "047"). Promo numbers
    lose their letter prefix ("SM60" -> "060"). Numbers in a set's subset, such
    as a Trainer Gallery, keep their prefix but lose leading zeros ("TG03" -> "TG3").
    Basic energy "numbers" such as "R" are not padded.
    """
    candidates = [card_number.zfill(3) if card_number[:1].isdigit() else card_number]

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

def fetch_card_from_pokemontcg_cdn(set_id: str, card_number: str) -> Optional[bytes]:
    pokemontcg_set_id = LIMITLESS_TO_POKEMONTCG_SET_ID[set_id]
    prefix = POKEMONTCG_NUMBER_PREFIX.get(set_id)
    if prefix is not None and card_number.isdigit():
        card_number = prefix + card_number.zfill(2)

    try:
        return request(POKEMONTCG_IMAGE_URL_TEMPLATE.format(set_id=pokemontcg_set_id, card_no=card_number)).content
    except HTTPError:
        return None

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
    limitless_set_id, limitless_number = limitless_card_id(set_id, card_number)
    card_art = None

    # 1. Sets that the Limitless CDN does not host
    if limitless_set_id in LIMITLESS_TO_POKEMONTCG_SET_ID:
        card_art = fetch_card_from_pokemontcg_cdn(limitless_set_id, limitless_number)

    # 2. All other sets, for both Pokemon TCG and Pokemon TCG Pocket
    if card_art is None:
        card_art = fetch_card_from_limitless(limitless_set_id, limitless_number)

    # 3. Cards that the CDNs miss, such as cards with an unknown set code
    if card_art is None:
        try:
            card_art = fetch_card_from_tcgdex(card_name, limitless_number)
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
