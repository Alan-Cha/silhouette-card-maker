from dataclasses import replace
from difflib import SequenceMatcher
from typing import Optional, Tuple

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response, RequestPolicy, perform_web_request, memoized_lookup
from plugins.keyforge.application.CardReference import entry_to_title, normalize_title, translate_special_characters
from plugins.keyforge.domain.KeyForgeCard import KeyForgeCard

API_URL = 'https://www.archonarcana.com/w139/api.php'
FUZZY_MATCH_THRESHOLD = 0.8
ARCHON_POLICY = RequestPolicy(follow_redirects=True, timeout=60, raise_errors=True)


async def search_title(query: str) -> Optional[str]:
    params = {
        'action': 'opensearch',
        'search': query,
        'limit': '10',
        'namespace': '0',
        'format': 'json',
    }

    # action=opensearch responds with a 4-element array, not an object:
    # [query, [matched titles], [descriptions], [urls]]. Index 1 is the titles.
    response = await perform_web_request(API_URL, params=params, policy=ARCHON_POLICY)
    if response is None:
        return None
    results = decode_json_response(response, API_URL)
    titles = results[1] if len(results) > 1 else []
    if not titles:
        return None

    normalized_query = normalize_title(query)

    # Prefer an exact match (ignoring case, spaces/underscores, accents, and typographic characters).
    for title in titles:
        if normalize_title(title) == normalized_query:
            return title

    # Last resort: accept the first result if it is a close match.
    first_title = titles[0]
    if SequenceMatcher(None, normalized_query, normalize_title(first_title)).ratio() >= FUZZY_MATCH_THRESHOLD:
        return first_title

    return None

async def query_page_image(title: str) -> Optional[Tuple[str, Optional[str]]]:
    # Look up a page by title through the MediaWiki API, following redirects. Returns
    # None if the page does not exist, otherwise (canonical title, original image URL
    # or None if the page has no image). This avoids fetching and scraping the rendered
    # wiki page, which the API returns as structured data directly.
    params = {
        'action': 'query',
        'titles': title,
        'prop': 'pageimages',
        'piprop': 'original',
        'redirects': '1',
        'format': 'json',
        # formatversion=2 returns query.pages as an array instead of an object
        # keyed by page ID, and a real boolean for "missing" instead of "".
        'formatversion': '2',
    }

    response = await perform_web_request(API_URL, params=params, policy=ARCHON_POLICY)
    if response is None:
        return None
    pages = decode_json_response(response, API_URL).get('query', {}).get('pages', [])
    page = pages[0] if pages else None

    if page is None or page.get('missing'):
        return None

    return page.get('title', title), page.get('original', {}).get('source')

async def resolve_reference(entry: str) -> Tuple[str, str]:
    title = translate_special_characters(entry_to_title(entry))
    result = await query_page_image(title)

    if result is None:
        # Exact title not found. Retry via search to handle casing and space/underscore differences.
        resolved = await search_title(title)
        if resolved is not None and resolved != title:
            result = await query_page_image(resolved)
        if resolved is not None:
            title = resolved

    if result is None:
        raise Exception(f'card not found on Archon Arcana: "{title}"')

    title, image_url = result
    if image_url is None:
        raise Exception(f'card image not found on Archon Arcana: "{title}"')

    return title, image_url

async def resolve_card(card: KeyForgeCard) -> KeyForgeCard:
    async def load():
        return await resolve_reference(str(card.name))
    # The local parser groups equivalent input spellings before this stage.
    # Resolve each distinct reference independently: exact MediaWiki titles
    # can differ in punctuation or accents even when their search keys match.
    title, url = await memoized_lookup(('archon-arcana-reference', str(card.name)), load)
    # The provider's canonical title is authoritative for deduplication and
    # cache identity, including redirects and aliases. Keep physical placements.
    return replace(card, id=title, name=title, image_url=url)


class ArchonArcanaImageSearcher(DirectImageSearcher[KeyForgeCard]):
    request_policy = ARCHON_POLICY

    def get_image_url(self, card: KeyForgeCard, face: CardFace) -> str | None:
        if face == CardFace.BACK:
            return None
        if not card.image_url:
            raise ValueError(f'card image not found on Archon Arcana: "{card.name}"')
        return card.image_url
