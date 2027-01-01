from asyncio import sleep
from base64 import b64decode
from urllib.parse import quote

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.abstraction_base.infrastructure.ImageManipulation import validate_image_bytes
from plugins.abstraction_base.infrastructure.WebRequest import RequestPolicy, perform_web_request
from plugins.mtg.domain.MPCFillCard import MPCFillCard

MPCFILL_URL = 'https://script.google.com/macros/s/AKfycbw8laScKBfxda2Wb0g63gkYDBdy8NWNxINoC4xDOwnCQ3JMFdruam1MdmNmN4wI5k4/exec?id='
MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 2

class MPCFillImageSearcher(ImageSearcher[MPCFillCard]):
    async def find_image_data(self, card: MPCFillCard, face: CardFace = CardFace.FRONT) -> bytes | None:
        source_id = card.artwork_id(face)
        if not source_id:
            return None

        error = None
        for attempt in range(MAX_ATTEMPTS):
            if attempt:
                await sleep(RETRY_DELAY_SECONDS)
            try:
                response = await perform_web_request(
                    MPCFILL_URL + quote(source_id, safe=''),
                    policy=RequestPolicy(follow_redirects=True, timeout=120.0,
                                         success_delay=0, raise_errors=True),
                )
                data = b64decode(response.content, validate=True)
                if not data:
                    raise ValueError('empty image response')
                return await validate_image_bytes(data)
            except Exception as exception:
                error = exception
        print(f'Warning: unable to fetch MPCFill artwork {source_id}: {error}')
        return None
