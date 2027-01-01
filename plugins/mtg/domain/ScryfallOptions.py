from dataclasses import dataclass, asdict
from hashlib import sha256
from json import dumps

from plugins.mtg.domain.ScryfallLanguage import ScryfallLanguage

@dataclass(frozen=True)
class ScryfallOptions:
    ignore_set_and_collector_number: bool = False
    prefer_older_sets: bool = False
    prefer_sets: tuple[str, ...] = ()
    ignore_sets: tuple[str, ...] = ()
    prefer_showcase: bool = False
    prefer_extra_art: bool = False
    prefer_langs: tuple[ScryfallLanguage, ...] = ()
    prefer_ub: bool = False
    ignore_ub: bool = False
    tokens: bool = False

    def image_cache_key(self) -> str:
        # Every setting which changes a selected image belongs in the cache key.
        # Tokens only affect deck expansion, not the parent card's image.
        settings = asdict(self)
        settings.pop('tokens')
        settings['prefer_langs'] = [lang.value for lang in self.prefer_langs]
        return sha256(dumps(settings, sort_keys=True).encode()).hexdigest()[:24]
