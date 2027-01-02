from os import path
from re import IGNORECASE, sub
from time import sleep

from requests import Response, Session

from utilities import guess_extension

session = Session()

CARD_ART_URL_TEMPLATE = 'https://www.gundam-gcg.com/en/images/cards/card/{card_number}.webp'

OUTPUT_CARD_ART_FILE_TEMPLATE = '{deck_index}{card_number}{quantity_counter}{extension}'

# A card's alternate prints (parallels, promos, etc.) have their own images on the
# official site, named '{card number}_p1', '_p2', ... Decklist sites name them
# differently (checked December 2026):
#   - ExBurst: '-ALT1', '-ALT2', ..., in the same order as the official site, so
#     '-ALT{n}' maps exactly to '_p{n}'. ExBurst only exports these suffixes when
#     "Include alternate arts" is ticked.
#   - DeckPlanet: '_PR', '_PR2', ..., in its own order, which doesn't always match the
#     official site. '_PR' is mapped to '_p1' as a best guess: this gets the matching
#     print for about 95% of '_PR' cards. For the rest, it downloads a different print
#     of the same card (e.g. DeckPlanet's 'GD01-005_PR' is the official 'GD01-005_p2').
#     '_PR2' and higher aren't mapped, so those cards fail with a 404 error.
#   - Limitless and Egman: decklists only contain base card numbers, because neither
#     site records which print a deck uses.
def to_image_card_number(card_number: str) -> str:
    card_number = sub(r'-ALT(\d+)$', r'_p\1', card_number)  # ExBurst
    return sub(r'_PR$', '_p1', card_number, flags=IGNORECASE)  # DeckPlanet

def request_bandai(query: str) -> Response:
    r = session.get(query, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.075)

    return r

def fetch_card(
    index: int,
    quantity: int,
    card_number: str,
    front_img_dir: str,
):
    # Query for card info
    card_art = request_bandai(CARD_ART_URL_TEMPLATE.format(card_number=to_image_card_number(card_number))).content
    
    if card_art is not None:
        extension = guess_extension(card_art)

        # Save image based on quantity
        for counter in range(quantity):
            image_path = path.join(front_img_dir, OUTPUT_CARD_ART_FILE_TEMPLATE.format(deck_index=str(index), card_number=card_number, quantity_counter=str(counter + 1), extension=extension))

            with open(image_path, 'wb') as f:
                f.write(card_art)

def get_handle_card(
    front_img_dir: str,
):
    def configured_fetch_card(index: int, card_number: str, quantity: int = 1):
        fetch_card(
            index,
            quantity,
            card_number,
            front_img_dir
        )

    return configured_fetch_card