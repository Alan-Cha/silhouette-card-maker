from __future__ import annotations


from plugins.pokemon.domain.PokemonCard import PokemonCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.abstraction_base.infrastructure.ImageManipulation import InvalidImageData, validate_image_bytes
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

LIMITLESS_TCG_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/{SET_ID}/{SET_ID}_{CARD_NUMBER}_R_EN_LG.png'

LIMITLESS_POCKET_URL_TEMPLATE = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/pocket/{SET_ID}/{SET_ID}_{CARD_NUMBER}_EN_SM.webp'
# pokemontcg.io search API: queries by name/number and returns JSON with image
# URLs. Requires two requests (search + image download).
POKEMONTCG_API_URL = 'https://api.pokemontcg.io/v2/cards'
# pokemontcg.io images CDN: serves card images as static files. If you know
# the set ID and card number, you can download the image directly in one
# request without querying the API.
POKEMONTCG_IMAGE_URL_TEMPLATE = 'https://images.pokemontcg.io/{SET_ID}/{CARD_NUMBER}_hires.png'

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

POKEMONTCG_QUERY_TEMPLATE = 'name:"{CARD_NAME}" number:{CARD_NUMBER}'

class PokemonImageSearcher(ImageSearcher[PokemonCard]):
    async def find_image_data(self, card: PokemonCard, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None
        print(card.id)
        number = str(card.card_number).zfill(3)
        urls = [
            LIMITLESS_TCG_URL_TEMPLATE.format(SET_ID=card.set, CARD_NUMBER=number),
            LIMITLESS_POCKET_URL_TEMPLATE.format(SET_ID=card.set, CARD_NUMBER=number),
        ]
        if card.set in LIMITLESS_TO_POKEMONTCG_SET_ID:
            urls.append(POKEMONTCG_IMAGE_URL_TEMPLATE.format(
                SET_ID=LIMITLESS_TO_POKEMONTCG_SET_ID[card.set], CARD_NUMBER=card.card_number))

        invalid = None
        for url in urls:
            response = await perform_web_request(url)
            data = await self.image_data_from_response(response)
            if data:
                try:
                    return await validate_image_bytes(data)
                except InvalidImageData as error:
                    invalid = error

        query = POKEMONTCG_QUERY_TEMPLATE.format(CARD_NAME=card.name, CARD_NUMBER=card.card_number)
        response = await perform_web_request(request_url=POKEMONTCG_API_URL, params={'q': query})
        cards = (decode_json_response(response, POKEMONTCG_API_URL).get('data') or []) if response is not None else []
        if cards:
            image_url = (cards[0].get('images') or {}).get('large')
            if image_url:
                data = await self.image_data_from_response(await perform_web_request(image_url))
                if data:
                    return await validate_image_bytes(data)
        if invalid is not None:
            raise invalid
        return None
