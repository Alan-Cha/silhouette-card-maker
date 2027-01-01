from __future__ import annotations

from re import sub

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher

from plugins.abstraction_base.domain.NameNormalization import normalize_string
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, perform_web_request

NETRUNNERDB_URL_TEMPLATE = 'https://api.netrunnerdb.com/api/v3/public/cards/{CARD_NAME}'
NRO_PROXY_URL_TEMPLATE = 'https://nro-public.s3.nl-ams.scw.cloud/nro/card-printings/v2/webp/english/card/{PRINT_ID}.webp'

class NROProxyImageSearcher(ImageSearcher[Card]):
    async def find_image_data(self, card: Card, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None

        # Query for card info using a normalized name of Latin scripts
        sanitized   = normalize_string(card.name)
        slugified_1 = sub(r'\s+|-|\.', '_', sanitized).lower() # Replace whitespace, dash, and period with underscores (ex. 'Pressure Spike', 'All-nighter', 'Ansel 1.0')
        slugified_2 = sub(r'_+', '_', slugified_1) # Flatten multiple underscores (ex. 'Dr. Nuka Vrolyck')
        slugified_3 = sub(r'_$', '', slugified_2) # Remove underscore when at the end of the string (ex. 'Melange Mining Corp.')

        print(slugified_3)

        url = NETRUNNERDB_URL_TEMPLATE.format(CARD_NAME=slugified_3)
        request_response = await perform_web_request(url)

        if request_response != None:
            json_response = decode_json_response(request_response, url)
            data = json_response.get('data')
            if isinstance(data, list):
                raise ValueError(f'Could not parse data for card "{card.name}"')

            # Get the latest printing id
            latest_print_id = ((data or {}).get('attributes') or {}).get('latest_printing_id')

            if latest_print_id != None:
                return await self.download_image_data(NRO_PROXY_URL_TEMPLATE.format(PRINT_ID=latest_print_id))
