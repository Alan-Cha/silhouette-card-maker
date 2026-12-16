from os import path
from re import sub
from time import sleep
from unicodedata import category, normalize

from requests import Response, Session

from utilities import clean_file_name, guess_extension

session = Session()

NETRUNNERDB_SET_URL_TEMPLATE = 'https://api.netrunnerdb.com/api/v3/public/card_sets/{set_name}'
NETRUNNERDB_URL_TEMPLATE = 'https://api.netrunnerdb.com/api/v3/public/cards/{card_name}'
NRO_PROXY_URL_TEMPLATE = 'https://nro-public.s3.nl-ams.scw.cloud/nro/card-printings/v2/webp/english/card/{print_id}.webp'

OUTPUT_CARD_ART_FILE_TEMPLATE = '{deck_index}{card_name}{quantity_counter}{extension}'

def request_api(query: str) -> Response:
    r = session.get(query, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.075)

    return r

def fetch_card(
    index: int,
    quantity: int,
    name: str,
    front_img_dir: str,
):
    # Query for card info
    # Query for a normalized name of Latin scripts
    sanitized = sub(r'[^A-Za-z0-9 \-\.]+', '', ''.join(c for c in normalize('NFD', name) if category(c) != 'Mn'))
    slugified_1 = sub(r'\s+|-|\.', '_', sanitized).lower() # Replace whitespace, dash, and period with underscores (ex. 'Pressure Spike', 'All-nighter', 'Ansel 1.0')
    slugified_2 = sub(r'_+', '_', slugified_1) # Flatten multiple underscores (ex. 'Dr. Nuka Vrolyck')
    slugified_3 = sub(r'_$', '', slugified_2) # Remove underscore when at the end of the string (ex. 'Melange Mining Corp.')
    json = request_api(NETRUNNERDB_URL_TEMPLATE.format(card_name=slugified_3)).json()

    if isinstance(json.get('data'), list) is True:
        raise ValueError(f'Could not parse data for card "{name}"')

    # Get the latest printing id
    latest_print_id = json.get('data').get('attributes').get('latest_printing_id')
    card_art_bytes = request_api(NRO_PROXY_URL_TEMPLATE.format(print_id=latest_print_id)).content

    if not card_art_bytes:
        raise ValueError(f"NRO proxy returned an empty response for print_id '{latest_print_id}' (name='{name}')")

    # The NRO proxy serves WebP; detect the real type rather than assuming .png,
    # so the file extension always matches its actual content.
    extension = guess_extension(card_art_bytes)

    # Save image based on quantity
    for counter in range(quantity):
        image_path = path.join(front_img_dir, OUTPUT_CARD_ART_FILE_TEMPLATE.format(deck_index=str(index), card_name=clean_file_name(name), quantity_counter=str(counter+1), extension=extension))

        with open(image_path, 'wb') as f:
            f.write(card_art_bytes)

def is_valid_set(set_name: str) -> bool:
    # Attempt to query for set info
    sanitized = sub(r'[^A-Za-z0-9 ]+', '', set_name)
    slugified = sub(r' ', '_', sanitized).lower()

    try:
        # request_api will throw an error depending on the status code
        request_api(NETRUNNERDB_SET_URL_TEMPLATE.format(set_name=slugified))
        return True
    except:
        return False

def get_handle_card(
    front_img_dir: str,
):
    def configured_fetch_card(index: int, name: str, quantity: int = 1):
        fetch_card(
            index,
            quantity,
            name,
            front_img_dir
        )

    return configured_fetch_card
