from enum import Enum

from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin, PROJECT_GAME_DIRECTORY, bind_format
from plugins.lotr_lcg.domain.LotRCard import LotRCard
from plugins.lotr_lcg.domain.ScenarioMode import ScenarioMode
from plugins.lotr_lcg.infrastructure.RingsDBDeckSearcher import RingsDBDeckSearcher, RingsDBFellowshipDeckSearcher
from plugins.lotr_lcg.infrastructure.HallOfBeornDeckSearcher import HallOfBeornDeckSearcher, RingsDBScenarioDeckSearcher
from plugins.lotr_lcg.infrastructure.LotRImageSearcher import LotRImageSearcher
from plugins.lotr_lcg.infrastructure.PlacementNaming import lotr_placement_stem

GAME_NAME = 'lotr_lcg'


class LotRDeckFormats(str, Enum):
    RINGSDB_URL = 'ringsdb_url'
    RINGSDB_FELLOWSHIP_URL = 'ringsdb_fellowship_url'
    RINGSDB_SCENARIO_URL = 'ringsdb_scenario_url'
    HALLOFBEORN_URL = 'hallofbeorn_url'


_SCENARIO_SEARCHERS = {
    LotRDeckFormats.RINGSDB_SCENARIO_URL: RingsDBScenarioDeckSearcher,
    LotRDeckFormats.HALLOFBEORN_URL: HallOfBeornDeckSearcher,
}


class LotRPlugin(ConfiguredGamePlugin[LotRCard]):
    game_name = GAME_NAME
    deck_format_enum = LotRDeckFormats
    image_searcher_factory = LotRImageSearcher
    has_double_sided_cards = True
    continue_on_card_error = True
    output_path = PROJECT_GAME_DIRECTORY
    placement_stem = staticmethod(lotr_placement_stem)
    deck_formats = {
        LotRDeckFormats.RINGSDB_URL: bind_format(URLDeckFormat, deck_searcher=RingsDBDeckSearcher),
        LotRDeckFormats.RINGSDB_FELLOWSHIP_URL: bind_format(URLDeckFormat, deck_searcher=RingsDBFellowshipDeckSearcher),
        **{mode: bind_format(URLDeckFormat, deck_searcher=searcher)
           for mode, searcher in _SCENARIO_SEARCHERS.items()},
    }

    def __init__(self, format: LotRDeckFormats | str, scenario_mode: str | ScenarioMode = ScenarioMode.NORMAL):
        self.scenario_mode = ScenarioMode(scenario_mode.lower())
        super().__init__(format)

    def create_deck_parser(self) -> DeckFormatLike[LotRCard]:
        searcher = _SCENARIO_SEARCHERS.get(self.deck_format)
        if searcher is not None:
            return URLDeckFormat(searcher(self.scenario_mode))
        return super().create_deck_parser()
