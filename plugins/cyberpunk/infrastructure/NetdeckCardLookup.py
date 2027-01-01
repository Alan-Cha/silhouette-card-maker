"""Resolve Cyberpunk card and printing metadata from Netdeck's search API."""
from re import compile
from typing import Any
from unicodedata import normalize

from plugins.abstraction_base.domain.CardIdentity import canonical_card_id
from plugins.abstraction_base.infrastructure.WebRequest import (
    decode_json_response, perform_web_request, request_metadata_map,
)
from plugins.cyberpunk.domain.CardPrinting import CardPrinting

CARD_SEARCH_URL = 'https://api.netdeck.gg/api/cards/cyberpunk'
_PAGE_SIZE = 60
_TITLE_SEPARATOR = compile(r'\s*[|:]\s*|\s+[–—]\s+')
_APOSTROPHES = str.maketrans({'‘': "'", '’': "'", 'ʼ': "'"})
NameKey = tuple[str, ...]
CardRecord = dict[str, Any]


def _normalize_name_part(name: str) -> str:
    return ' '.join(normalize('NFC', name).translate(_APOSTROPHES).split())


def _name_parts(name: str) -> NameKey:
    """Split the export's name and subtitle without losing significant punctuation."""
    return tuple(_normalize_name_part(part) for part in _TITLE_SEPARATOR.split(name.strip(), maxsplit=1))


def _name_key(name: str) -> NameKey:
    return tuple(part.casefold() for part in _name_parts(name))


def _provider_name(data: CardRecord) -> NameKey | None:
    name, subtitle = data.get('name'), data.get('subname')
    if isinstance(name, str) and name.strip() and 'subname' in data:
        base = _normalize_name_part(name).casefold()
        if isinstance(subtitle, str) and subtitle.strip():
            return base, _normalize_name_part(subtitle).casefold()
        if subtitle is None or subtitle == '':
            return (base,)
    for value in (data.get('display_name'), data.get('canonical_name'), name):
        if isinstance(value, str) and value.strip():
            return _name_key(value)
    return None


async def _search_cards(term: str) -> list[CardRecord] | None:
    """Read the search envelope, following pagination only when required."""
    # Quotes delimit Netdeck's name query; HTTPX handles the URL encoding.
    escaped = term.replace('\\', '\\\\').replace('"', '\\"')
    cards = []
    offset = 0
    expected_total = None
    while True:
        response = await perform_web_request(
            CARD_SEARCH_URL,
            params={'q': f'n:"{escaped}"', 'limit': _PAGE_SIZE, 'offset': offset},
        )
        if response is None:
            return None
        data = decode_json_response(response, CARD_SEARCH_URL)
        if not isinstance(data, dict) or not isinstance(items := data.get('items'), list):
            raise ValueError('Expected Netdeck card search results with an items array')
        if 'offset' in data and (type(data['offset']) is not int or data['offset'] != offset):
            raise ValueError('Netdeck card search returned an unexpected page offset')
        limit = data.get('limit', _PAGE_SIZE)
        if type(limit) is not int or not 0 < limit <= _PAGE_SIZE or len(items) > limit:
            raise ValueError('Netdeck card search returned an invalid page limit')
        cards.extend(item for item in items if isinstance(item, dict))
        next_offset = offset + len(items)

        # A short, unpaginated response without a total can still be complete.
        # Never assume a full page or a partially fetched search is complete.
        if 'total' not in data:
            if expected_total is not None or len(items) == limit:
                raise ValueError('Netdeck card search is missing a pagination total')
            return cards
        total = data['total']
        if type(total) is not int or total < next_offset:
            raise ValueError('Netdeck card search returned an invalid pagination total')
        if expected_total is not None and total != expected_total:
            raise ValueError('Netdeck card search returned an inconsistent pagination total')
        if next_offset == total:
            return cards
        if not items:
            raise ValueError('Netdeck card search returned an incomplete page')
        expected_total = total
        offset = next_offset


def _default_printing(data: CardRecord) -> CardPrinting | None:
    """Resolve only a unique nested printing matching the provider's default ID."""
    slug = data.get('slug')
    try:
        primary_id, selected_id = data.get('printing_id'), data.get('selected_printing_id')
        primary = CardPrinting(primary_id, slug) if primary_id is not None else None
        selected = CardPrinting(selected_id, slug) if selected_id is not None else None
        if (primary is not None and selected is not None
                and canonical_card_id(primary.printing_id) != canonical_card_id(selected.printing_id)):
            return None
        default = selected or primary
        if default is not None:
            _select_printing(data, default)
        return default
    except ValueError:
        return None


async def lookup_default_printing(card_name: str) -> CardPrinting | None:
    parts = _name_parts(card_name)
    if not all(parts):
        return None
    expected = tuple(part.casefold() for part in parts)

    # A name search can return several cards with different subtitles. Cache
    # the base-name search results and alias the matched card by its real slug.
    cache = request_metadata_map(('cyberpunk-card-search',), {})
    query_key = ('name', expected[0])
    cards = cache.get(query_key)
    if cards is None:
        cards = await _search_cards(parts[0])
    if cards is None:
        return None
    matches = [item for item in cards if _provider_name(item) == expected]
    if len(matches) != 1:
        return None
    card = matches[0]
    printing = _default_printing(card)
    if printing is not None:
        cache[query_key] = cards
        # A later image-URL refresh should not be overwritten by an older
        # name-query snapshot. Only the card's canonical slug is aliased.
        cache.setdefault(('slug', printing.slug), card)
    return printing


def _image_url(value: Any) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _select_printing(card: CardRecord, requested: CardPrinting) -> CardRecord:
    """Require an exact, unique nested printing identity for either lookup."""
    expected = canonical_card_id(requested.printing_id)
    matches = []
    printings = card.get('printings')
    for item in printings if isinstance(printings, list) else []:
        if not isinstance(item, dict):
            continue
        try:
            printing = CardPrinting(item.get('id'), requested.slug)
        except ValueError:
            continue
        if canonical_card_id(printing.printing_id) == expected:
            matches.append(item)

    if len(matches) > 1:
        raise ValueError(f'Netdeck returned ambiguous artwork for Cyberpunk printing '
                         f'"{requested.printing_id}" for "{requested.slug}"')

    if not matches:
        raise ValueError(f'Netdeck card details do not match requested Cyberpunk printing '
                         f'"{requested.printing_id}" for "{requested.slug}"')
    return matches[0]


def _printing_image_url(card: CardRecord, requested: CardPrinting) -> str | None:
    """Select the exact nested artwork; the outer image is only its default."""
    if (url := _image_url(_select_printing(card, requested).get('image_url'))) is not None:
        return url

    # If the matched default's nested image is absent, its verified card-level
    # image is still for that same printing, never for an alternate printing.
    default = _default_printing(card)
    if (default is not None
            and canonical_card_id(default.printing_id) == canonical_card_id(requested.printing_id)):
        return _image_url(card.get('image_url'))
    return None


async def lookup_printing_image_url(printing: CardPrinting, *, refresh: bool = False) -> str | None:
    """Return the exact printing's image URL, refreshing stale card metadata once."""
    cache = request_metadata_map(('cyberpunk-card-search',), {})
    key = ('slug', printing.slug)
    stale_key = ('stale-printing', printing.slug, canonical_card_id(printing.printing_id))
    if refresh:
        # A failed artwork download invalidates this printing's URL, not the
        # entire card record. Keep other variants available during a refresh.
        cache[stale_key] = True
    if not cache.get(stale_key) and key in cache:
        url = _printing_image_url(cache[key], printing)
        if url is not None:
            return url
        # A name search may have returned the ID without usable artwork.
        # Reload the same search API, not a separate printing endpoint.

    cards = await _search_cards(printing.slug)
    if cards is None:
        return None
    matches = [item for item in cards if item.get('slug') == printing.slug]
    if len(matches) != 1:
        raise ValueError(f'Netdeck card details do not match requested Cyberpunk printing '
                         f'"{printing.printing_id}" for "{printing.slug}"')
    card = matches[0]
    url = _printing_image_url(card, printing)
    # A valid matching card remains useful for its other printing variants,
    # even when this individual printing does not currently have an image.
    cache[key] = card
    cache.pop(stale_key, None)
    return url
