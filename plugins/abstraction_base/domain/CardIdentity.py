from hashlib import sha256
from json import dumps

from plugins.abstraction_base.domain.NameNormalization import normalize_string


def canonical_card_id(identifier: str | int) -> str:
    """Logical identity shared with storage; preserve the supplied Card.id value."""
    return str(identifier)


def card_id(name: str, *identity) -> str:
    """Stable, readable identity for a card with variant-specific attributes.

    The algorithm is the original MTG identity format; moving it does not
    change existing MTG printing or MPCFill artwork keys.
    """
    stem = normalize_string(name.replace('_', ' ')).strip().replace(' ', '_')[:60] or 'card'
    digest = sha256(dumps(identity, ensure_ascii=False).encode('utf-8')).hexdigest()[:24]
    return f'{stem}_{digest}'
