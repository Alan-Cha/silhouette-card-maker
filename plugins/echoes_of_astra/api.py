from os import path
from time import sleep

from requests import Response, Session

from utilities import clean_file_name

ASTRA_DECK_URL_TEMPLATE = 'https://pphqxjttokwymgemkqvh.supabase.co/rest/v1/decks?select=id,is_public,deck_cards(quantity,cards(*))&id=eq.{deck_id}'

session = Session()

# Supabase public/anon key - this is intentionally public and safe to commit.
# It only provides read access to public decks via Row Level Security (RLS).
ASTRA_ANON_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwaHF4anR0b2t3eW1nZW1rcXZoIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTg3MzQ3OTcsImV4cCI6MjA3NDMxMDc5N30.z-xZSeC4Jl_s3EpeoCXfD8nl6Q4yDV6EohAgmsSUaS0'

def get_astra_deck(deck_id: str):

    headers = {
        'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*',
        'ApiKey': ASTRA_ANON_KEY
    }

    url = ASTRA_DECK_URL_TEMPLATE.format(deck_id=deck_id)
    resp = session.get(url, headers=headers, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    decklist = data[0].get('deck_cards', [])

    return decklist

def request_astra(query: str) -> Response:
    r = session.get(query, headers = {'user-agent': 'silhouette-card-maker/0.1', 'accept': '*/*'})

    # Check for 2XX response code
    r.raise_for_status()

    sleep(0.075)

    return r

def fetch_card(
    index: int,
    quantity: int,
    card_name: str,
    image_url: str,
    front_img_dir: str,
):
    card_art = request_astra(image_url).content
    clean_card_name = clean_file_name(card_name)

    for counter in range(quantity):
        image_path = path.join(front_img_dir, f'{str(index)}{clean_card_name}{str(counter + 1)}.png')

        with open(image_path, 'wb') as f:
            f.write(card_art)

def get_handle_card(
    front_img_dir: str,
):
    def configured_fetch_card(index: int, card_name: str, image_url: str, quantity: int = 1):
        fetch_card(
            index,
            quantity,
            card_name,
            image_url,
            front_img_dir
        )

    return configured_fetch_card
