from os import path
from time import sleep

from requests import Response, Session
from requests.exceptions import HTTPError

from utilities import clean_file_name, guess_extension

# pokemoncard.io serves two versions of each card image: a high-resolution JPG
# (about 733x1024) and a standard PNG (about 245x342).
POKEMONCARD_IO_HIRES_URL_TEMPLATE = 'https://images.pokemoncard.io/images/{set_id}/{set_id}-{card_no}_hiresopt.jpg'
POKEMONCARD_IO_STANDARD_URL_TEMPLATE = 'https://images.pokemoncard.io/images/{set_id}/{set_id}-{card_no}.png'

session = Session()

def request_pokemoncard_io(url: str) -> Response:
    r = session.get(url, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.1)

    return r

def request_image(url: str) -> bytes:
    r = request_pokemoncard_io(url)

    # A missing image can be answered with an HTML page instead of an image
    content_type = r.headers.get('content-type', '')
    if not content_type.startswith('image/'):
        raise ValueError(f'Expected an image from {url}, but got "{content_type}"')

    return r.content

def fetch_card(
    index: int,
    quantity: int,
    set_id: str,
    card_number: str,
    front_img_dir: str,
):
    card_art = None

    # Try the high-resolution image first. Some cards may not have one, so
    # fall back to the standard image for this card only.
    try:
        url = POKEMONCARD_IO_HIRES_URL_TEMPLATE.format(set_id=set_id, card_no=card_number)
        card_art = request_image(url)
    except (HTTPError, ValueError):
        pass

    if card_art is None:
        try:
            url = POKEMONCARD_IO_STANDARD_URL_TEMPLATE.format(set_id=set_id, card_no=card_number)
            card_art = request_image(url)
        except (HTTPError, ValueError) as e:
            raise Exception(f'Failed to fetch card (set: {set_id}, number: {card_number}): {e}')

    extension = guess_extension(card_art)

    # The export has no card names, so the card code takes the place of the name
    card_code = f'{set_id}-{card_number}'

    for counter in range(quantity):
        image_path = path.join(front_img_dir, f'{str(index)}{clean_file_name(card_code)}{str(counter + 1)}{extension}')

        with open(image_path, 'wb') as f:
            f.write(card_art)

def get_handle_card(
    front_img_dir: str,
):
    def configured_fetch_card(index: int, card_name: str, set_id: str, card_number: str, quantity: int = 1):
        fetch_card(
            index,
            quantity,
            set_id,
            card_number,
            front_img_dir
        )

    return configured_fetch_card
