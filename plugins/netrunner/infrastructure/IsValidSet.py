from re import sub

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request, memoized_lookup

NETRUNNERDB_SET_URL_TEMPLATE = 'https://api.netrunnerdb.com/api/v3/public/card_sets/{SET_NAME}'

async def is_valid_set(set_name: str) -> bool:
    
    # Attempt to query for set info
    sanitized = sub(r'[^A-Za-z0-9 ]+', '', set_name)
    slugified = sub(r' ', '_', sanitized).lower()

    url = NETRUNNERDB_SET_URL_TEMPLATE.format(SET_NAME=slugified)

    async def lookup():
        return True if await perform_web_request(url) is not None else None

    return bool(await memoized_lookup(('netrunner-set', url), lookup))
