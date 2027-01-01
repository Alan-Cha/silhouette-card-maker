from re import Match, Pattern
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.application.DeckSearcherPort import DeckSearcherLike


class DeckSearcher(DeckSearcherLike[C]):
    URL_PATTERN: Pattern[str] | None = None
    URL_PATTERNS: tuple[Pattern[str], ...] = ()
    fullmatch_urls = False

    def __init__(self):
        if not (self.URL_PATTERNS or self.URL_PATTERN):
            raise ValueError(f'{type(self).__name__}: configure URL_PATTERN or URL_PATTERNS')

    def match_url(self, deck_url: str) -> Match[str] | None:
        patterns = self.URL_PATTERNS or ((self.URL_PATTERN,) if self.URL_PATTERN else ())
        for pattern in patterns:
            match = (pattern.fullmatch if self.fullmatch_urls else pattern.match)(deck_url.strip())
            if match:
                return match
        return None

    async def is_url_for_deck(self, deck_url: str) -> bool:
        return self.match_url(deck_url) is not None
