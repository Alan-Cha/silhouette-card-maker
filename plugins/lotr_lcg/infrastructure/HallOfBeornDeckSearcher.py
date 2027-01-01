from re import compile, sub

from httpx import Response

from plugins.abstraction_base.application.DeckEntryParser import parse_entries
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.infrastructure.DeckSearcherAdapter import DeckSearcher
from plugins.abstraction_base.infrastructure.WebRequest import RequestPolicy, decode_json_response, memoized_lookup, perform_web_request
from plugins.lotr_lcg.domain.LotRCard import LotRCard
from plugins.lotr_lcg.domain.ScenarioMode import ScenarioMode
from plugins.lotr_lcg.infrastructure.RingsDBClient import BARE_ID_PATTERN, RINGSDB_BASE_URL, request_ringsdb

HALL_BASE_URL = 'https://hallofbeorn.com'
HALL_POLICY = RequestPolicy(follow_redirects=True, timeout=60, success_delay=0.05, raise_errors=True)


async def request_hall(url: str) -> Response:
    response = await perform_web_request(url, policy=HALL_POLICY)
    if response is None:
        raise ValueError(f'Hall of Beorn did not return a response for {url}')
    return response


async def fetch_all_scenarios() -> list[dict]:
    async def load():
        url = f'{HALL_BASE_URL}/Export/Scenarios'
        return decode_json_response(await request_hall(url), url)
    return await memoized_lookup('hall-scenarios', load)


def find_scenario_slug(title: str, scenarios: list[dict]) -> str | None:
    """Look up a scenario's exact slug by title (case-insensitive, exact
    match against `scenarios`). None if no scenario has that title."""
    normalized = title.strip().lower()
    for scenario in scenarios:
        if scenario.get("Title", "").strip().lower() == normalized:
            return scenario.get("Slug")
    return None


def normalize_slug(value: str) -> str:
    return sub(r"[^a-z0-9]", "", value.lower())


def find_scenario_slug_fuzzy(slug: str, scenarios: list[dict]) -> str | None:
    """Find a scenario whose Slug matches once punctuation/casing is
    ignored -- Hall of Beorn's HTML page accepts slightly looser slugs
    than /Export/Scenarios/{slug} does (e.g. "...-Campaign" for the real
    "...-(Campaign)"), so a slug from a pasted page URL may not match exactly."""
    normalized_target = normalize_slug(slug)
    for scenario in scenarios:
        candidate = scenario.get("Slug", "")
        if normalize_slug(candidate) == normalized_target:
            return candidate
    return None


async def fetch_scenario_by_slug(slug: str, scenarios: list[dict] | None = None) -> dict:
    async def fetch(value):
        url = f'{HALL_BASE_URL}/Export/Scenarios/{value}'
        return decode_json_response(await request_hall(url), url)
    data = await fetch(slug)
    if isinstance(data, dict):
        return data
    if scenarios is None:
        scenarios = await fetch_all_scenarios()
    fuzzy = find_scenario_slug_fuzzy(slug, scenarios)
    if fuzzy and fuzzy != slug:
        data = await fetch(fuzzy)
        if isinstance(data, dict):
            return data
    raise ValueError(str(data))


async def load_card_image_index() -> dict[str, str]:
    async def load():
        url = f'{HALL_BASE_URL}/Export/Cards/OFFICIAL'
        cards = decode_json_response(await request_hall(url), url)
        return {card['url'].rsplit('/', 1)[-1]: card['imagesrc']
                for card in cards if card.get('url') and card.get('imagesrc')}
    return await memoized_lookup('hall-card-image-index', load)


class HallOfBeornDeckSearcher(DeckSearcher[LotRCard]):
    URL_PATTERNS = (compile(r'https?://(?:www\.)?hallofbeorn\.com/LotR/Scenarios/([^\s/]+)\s*$'),)
    match_mode = 'fullmatch'

    def __init__(self, scenario_mode: ScenarioMode = ScenarioMode.NORMAL):
        super().__init__()
        self.scenario_mode = scenario_mode

    async def resolve_scenario(self, reference: str) -> tuple[str, list[dict] | None]:
        print(f'Scenario: {reference} (mode: {self.scenario_mode.value})')
        return reference, None

    def iter_entries(self, scenario, image_index):
        for quest in scenario.get('QuestCards') or []:
            front = quest.get('Front') or {}
            back = quest.get('Back') or {}
            yield (quest.get('Slug') or quest.get('Title', ''), quest.get('Title', ''),
                   front.get('ImagePath'), quest.get('Quantity') or 1, back.get('ImagePath'))
        field = {
            ScenarioMode.NORMAL: 'NormalQuantity',
            ScenarioMode.EASY: 'EasyQuantity',
            ScenarioMode.NIGHTMARE: 'NightmareQuantity',
        }[self.scenario_mode]
        for card in scenario.get('ScenarioCards') or []:
            quantity = card.get(field) or 0
            if quantity > 0:
                slug = card.get('Slug', '')
                yield slug, card.get('Title', ''), image_index.get(slug), quantity, None

    async def extract_deck_from_url(self, deck_url: str) -> Deck[LotRCard]:
        match = self.match_url(deck_url)
        if match is None:
            return Deck([])
        slug, scenarios = await self.resolve_scenario(match.group(1))
        image_index = await load_card_image_index()
        scenario = await fetch_scenario_by_slug(slug, scenarios)

        async def parse_entry(entry, index):
            code, name, url, quantity, back = entry
            return LotRCard.from_provider(card_code=code, name=name, image_url=url, quantity=quantity,
                                          back_image_url=back, index=index, scenario=True)

        return await parse_entries(self.iter_entries(scenario, image_index), parse_entry)


class RingsDBScenarioDeckSearcher(HallOfBeornDeckSearcher):
    URL_PATTERNS = (
        compile(r'https?://(?:www\.)?ringsdb\.com/api/public/scenario/(\d+)\.json\s*$'),
        BARE_ID_PATTERN,
    )

    async def resolve_scenario(self, reference: str) -> tuple[str, list[dict]]:
        scenarios = await fetch_all_scenarios()
        url = f'{RINGSDB_BASE_URL}/api/public/scenario/{reference}.json'
        metadata = decode_json_response(await request_ringsdb(url), url)
        name = metadata.get('name', reference)
        slug = find_scenario_slug(name, scenarios)
        if slug is None:
            raise ValueError(
                f'Could not find a Hall of Beorn scenario titled "{name}" (from RingsDB scenario ID {reference}). '
                'Find the scenario at https://hallofbeorn.com/LotR/Scenarios/ and pass its URL with hallofbeorn_url instead.'
            )
        print(f'Scenario: {name} (ID: {reference}, mode: {self.scenario_mode.value})')
        return slug, scenarios
