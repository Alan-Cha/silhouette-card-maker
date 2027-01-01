from re import Match, Pattern
from typing import Literal
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.application.DeckSearcherPort import DeckSearcherLike


class DeckSearcher(DeckSearcherLike[C]):
    URL_PATTERNS: tuple[Pattern[str], ...] = ()
    match_mode: Literal['match', 'fullmatch', 'search'] = 'match'

    def __init__(self):
        if not self.URL_PATTERNS:
            raise ValueError(f'{type(self).__name__}: configure URL_PATTERNS')
        if self.match_mode not in ('match', 'fullmatch', 'search'):
            raise ValueError(f'{type(self).__name__}: invalid URL match mode')

    def match_url(self, deck_url: str) -> Match[str] | None:
        for pattern in self.URL_PATTERNS:
            match = getattr(pattern, self.match_mode)(deck_url.strip())
            if match:
                return match
        return None

    async def is_url_for_deck(self, deck_url: str) -> bool:
        return self.match_url(deck_url) is not None
