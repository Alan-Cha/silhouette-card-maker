from plugins.abstraction_base.infrastructure.WebRequest import (
    RequestPolicy, perform_web_request,
)


async def request_scryfall(url, params=None):
    """Scryfall's status and host-specific delays, using the common transport."""
    delay = (0.5 if 'cards/search' in url or 'cards/named' in url
             else 0.1 if 'api.scryfall.com' in url else 0)
    return await perform_web_request(
        url, params=params or {},
        policy=RequestPolicy(
            follow_redirects=True, timeout=30.0, retries=3,
            retry_statuses=frozenset({429}), retry_delay=30,
            success_delay=delay, raise_errors=True,
        ),
    )
