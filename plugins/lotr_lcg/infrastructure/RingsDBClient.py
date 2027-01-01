"""RingsDB transport shared by deck, scenario and image adapters."""
from re import compile

from httpx import Response

from plugins.abstraction_base.infrastructure.WebRequest import RequestPolicy, perform_web_request

RINGSDB_BASE_URL = 'https://ringsdb.com'
RINGSDB_POLICY = RequestPolicy(follow_redirects=True, timeout=30, success_delay=0.05, raise_errors=True)
BARE_ID_PATTERN = compile(r'(\d+)\s*$')


async def request_ringsdb(url: str) -> Response:
    response = await perform_web_request(url, policy=RINGSDB_POLICY)
    if response is None:
        raise ValueError(f'RingsDB did not return a response for {url}')
    return response
