from __future__ import annotations

from re import compile

from plugins.bushiroad.domain.BushiroadCard import BushiroadCard
from plugins.abstraction_base.infrastructure.JSONDeckSearcher import JSONDeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_WEB_HEADERS
from plugins.bushiroad.domain.BushiroadGame import BushiroadGameTitle

BUSHIROAD_GAME_TITLE_ID_MAPPING = {
    '1': BushiroadGameTitle.CARDFIGHT_VANGUARD,
    '2': BushiroadGameTitle.WEISS_SCHWARZ,
    '6': BushiroadGameTitle.SHADOWVERSE_EVOLVE,
    '7': BushiroadGameTitle.GODZILLA,
    '8': BushiroadGameTitle.HOLOLIVE,
    '9': BushiroadGameTitle.PALWORLD,
}

class BushiroadDeckSearcher(JSONDeckSearcher[BushiroadCard]):

    URL_PATTERNS = (compile(r'https?:\/\/decklog(?:-en)?\.bushiroad\.com\/view\/(\w+)\s*'),)
    API_TEMPLATE = 'https://decklog-en.bushiroad.com/system/app/api/view/{deck_id}'
    DECKLOG_REFERER = 'https://decklog-en.bushiroad.com/'

    def request_for_match(self, match):
        url, options = super().request_for_match(match)
        return url, dict(options, headers=dict(DEFAULT_WEB_HEADERS, referer=self.DECKLOG_REFERER))

    def iter_card_entries(self, data):
        game = BUSHIROAD_GAME_TITLE_ID_MAPPING.get(str(data.get('game_title_id')))
        if game is not None:
            for section in ('list', 'p_list', 'sub_list'):
                for row in data.get(section) or []:
                    yield game, row

    async def parse_entry(self, entry, index):
        game, row = entry
        name = row.get('name')
        if not isinstance(name, str) or not name.strip():
            return None
        front_url = (row.get('img') or '').strip()
        custom = row.get('custom_param') or {}
        back_url = (custom.get('rev_img') or '').strip() if custom.get('is_bothsides') else ''
        return BushiroadCard.from_card_data(name, row.get('num'), index, game, front_url, back_url)
