from urllib.parse import parse_qs, quote, urlencode, urlparse, urlunparse

from httpx import HTTPStatusError

from plugins.mtg.domain.MTGCard import MTGCard
from plugins.mtg.infrastructure.ScryfallLanguageMapping import to_scryfall_api_lang
from plugins.mtg.domain.ScryfallOptions import ScryfallOptions
from plugins.mtg.infrastructure.ScryfallWebRequest import request_scryfall

API_URL = 'https://api.scryfall.com/cards'


def append_search_filter(uri, filter_term):
    parsed = urlparse(uri)
    params = parse_qs(parsed.query, keep_blank_values=True)
    params['q'] = [params.get('q', [''])[0] + ' ' + filter_term]
    return urlunparse(parsed._replace(query=urlencode(params, doseq=True)))


async def _all_printings(uri):
    printings = []
    visited = set()
    while uri and uri not in visited:
        visited.add(uri)
        response = (await request_scryfall(uri)).json()
        printings.extend(response.get('data', []))
        uri = response.get('next_page') if response.get('has_more') else None
    return printings


from plugins.mtg.application.RelatedCardResolverPort import RelatedCardResolverLike


class ScryfallCardSearcher(RelatedCardResolverLike):
    def __init__(self, options: ScryfallOptions):
        self.options = options
        self._resolved = {}

    async def fetch_printings(self, uri, name):
        options = self.options
        if options.prefer_ub or options.ignore_ub:
            # As before, prefer_ub takes precedence when both flags are present.
            filter_term = 'is:ub' if options.prefer_ub else '-is:ub'
            try:
                filtered = await _all_printings(append_search_filter(uri, filter_term))
            except HTTPStatusError:
                filtered = []
            if filtered:
                return filtered
            flag = '--prefer_ub' if options.prefer_ub else '--ignore_ub'
            print(f'No matching printings for "{name}". Ignoring {flag}.')
        return await _all_printings(uri)

    def select_printing(self, printings, default, name):
        options = self.options
        if options.ignore_sets:
            ignored = {value.lower() for value in options.ignore_sets}
            remaining = [card for card in printings if card['set'] not in ignored]
            if remaining:
                printings = remaining
            else:
                print(f'All printings for "{name}" are in ignored sets. Ignoring --ignore_set.')
        if options.prefer_older_sets:
            printings = list(reversed(printings))

        # Soft preferences: narrow only when there is a match, in priority order.
        filters = [
            *[lambda card, lang=lang: card.get('lang') == to_scryfall_api_lang(lang)
              for lang in options.prefer_langs],
            lambda card: card.get('nonfoil', False),
            lambda card: not card.get('digital', False),
            lambda card: not card.get('promo', False),
            *[lambda card, code=code.lower(): card.get('set') == code
              for code in options.prefer_sets],
            lambda card: options.prefer_showcase == ('showcase' in (card.get('frame_effects') or [])),
            lambda card: options.prefer_extra_art == (
                bool(card.get('full_art')) or card.get('border_color') == 'borderless'
                or 'extendedart' in (card.get('frame_effects') or [])
            ),
        ]
        pool = printings
        for condition in filters:
            pool = [card for card in pool if condition(card)] or pool
        if not pool:
            print(f'No printings found for "{name}" with preferred options. Using default instead.')
        return pool[0] if pool else default

    async def resolve_printing(self, card: MTGCard):
        if card.id in self._resolved:
            return self._resolved[card.id]

        options = self.options
        if (card.is_token or not options.ignore_set_and_collector_number) and card.set_code and card.collector_number:
            url = f'{API_URL}/{quote(card.set_code, safe="")}/{quote(card.collector_number, safe="")}'
            printing = (await request_scryfall(url)).json()
        else:
            try:
                printing = (await request_scryfall(f'{API_URL}/named', {'exact': card.name})).json()
            except HTTPStatusError as error:
                if error.response.status_code != 404:
                    raise
                result = (await request_scryfall(
                    f'{API_URL}/search', {'q': f'flavor_name:"{card.name}"', 'unique': 'cards'},
                )).json()
                if not result.get('data'):
                    raise
                printing = result['data'][0]
                print(f'Found by flavor name: {printing["name"]}')

            needs_filtering = any((
                options.prefer_langs, options.prefer_older_sets, options.prefer_sets,
                options.ignore_sets, options.prefer_showcase, options.prefer_extra_art,
                options.prefer_ub, options.ignore_ub,
            ))
            if needs_filtering:
                printings = await self.fetch_printings(printing['prints_search_uri'], card.name)
                printing = self.select_printing(printings, printing, card.name)

        self._resolved[card.id] = printing
        return printing

    async def related_tokens(self, card: MTGCard) -> list[MTGCard]:
        # The legacy direct-image paths bypassed Scryfall lookup and token expansion.
        if card.front_url or card.back_url or card.is_token:
            return []
        printing = await self.resolve_printing(card)
        tokens = []
        for part in printing.get('all_parts') or []:
            if part.get('component') != 'token':
                continue
            try:
                token_printing = (await request_scryfall(part['uri'])).json()
                token = MTGCard.from_card_data(
                    part['name'], card.quantity, card.placements[0],
                    token_printing['set'], token_printing['collector_number'], is_token=True,
                )
                token.placements = list(card.placements)
                self._resolved[token.id] = token_printing
                tokens.append(token)
            except Exception as error:
                print(f'Warning: could not resolve token {part.get("name")}: {error}')
        return tokens
