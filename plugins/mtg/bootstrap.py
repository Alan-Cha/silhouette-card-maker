from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.mtg.infrastructure.MTGDeckSearcher import MTGDeckSearcher
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from pathlib import Path
from typing import cast
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.application.ImageRepositoryPort import ImageRepositoryLike
from plugins.mtg.domain.MPCFillCard import MPCFillCard
from plugins.mtg.application.MPCFillWorkflow import download_deck
from plugins.mtg.application.RelatedCards import RelatedCards
from plugins.abstraction_base.infrastructure.CachedImageRepository import CachedImageRepository
from plugins.abstraction_base.infrastructure.ImageCacheAdapter import ImageCacheAdapter
from plugins.mtg.application.CubeCobraCSVDeckFormat import CubeCobraCSVDeckFormat
from plugins.mtg.application.DEKDeckFormat import DEKDeckFormat
from plugins.mtg.application.DeckstatsDeckFormat import DeckstatsDeckFormat
from plugins.mtg.application.MoxfieldDeckFormat import MoxfieldDeckFormat
from plugins.mtg.application.MPCFillXMLDeckFormat import MPCFillXMLDeckFormat
from plugins.mtg.application.MTGADeckFormat import MTGADeckFormat
from plugins.mtg.application.MTGODeckFormat import MTGODeckFormat
from plugins.mtg.application.ScryfallJSONDeckFormat import ScryfallJSONDeckFormat
from plugins.mtg.application.SimpleDeckFormat import SimpleDeckFormat
from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat
from plugins.mtg.domain.ScryfallOptions import ScryfallOptions
from plugins.mtg.infrastructure.MPCFillImageRepository import MPCFillImageRepository
from plugins.mtg.infrastructure.MPCFillImageSearcher import MPCFillImageSearcher
from plugins.mtg.infrastructure.ScryfallCardSearcher import ScryfallCardSearcher
from plugins.mtg.infrastructure.ScryfallImageSearcher import ScryfallImageSearcher

GAME_NAME = 'mtg'


class MTGDeckFormats(str, Enum):
    ARCHIDEKT = 'archidekt'
    CUBECOBRA_CSV = 'cubecobra_csv'
    DECKSTATS = 'deckstats'
    DEK = 'dek'
    MOXFIELD = 'moxfield'
    MPCFILL_XML = 'mpcfill_xml'
    MTGA = 'mtga'
    MTGO = 'mtgo'
    SCRYFALL_JSON = 'scryfall_json'
    SIMPLE = 'simple'
    URL = 'url'


class MTGPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = MTGDeckFormats
    has_double_sided_cards = True

    deck_formats = {
        MTGDeckFormats.ARCHIDEKT: MoxfieldDeckFormat,
        MTGDeckFormats.CUBECOBRA_CSV: CubeCobraCSVDeckFormat,
        MTGDeckFormats.DECKSTATS: DeckstatsDeckFormat,
        MTGDeckFormats.DEK: DEKDeckFormat,
        MTGDeckFormats.MOXFIELD: MoxfieldDeckFormat,
        MTGDeckFormats.MPCFILL_XML: MPCFillXMLDeckFormat,
        MTGDeckFormats.MTGA: MTGADeckFormat,
        MTGDeckFormats.MTGO: MTGODeckFormat,
        MTGDeckFormats.SCRYFALL_JSON: ScryfallJSONDeckFormat,
        MTGDeckFormats.SIMPLE: SimpleDeckFormat,
        MTGDeckFormats.URL: bind_format(URLDeckFormat, deck_searcher=MTGDeckSearcher, allow_multiple_urls=lambda: False),
    }

    def __init__(self, format: MTGDeckFormats | str, options: ScryfallOptions = ScryfallOptions()):
        self.options = options
        is_mpcfill = MTGDeckFormats(format) == MTGDeckFormats.MPCFILL_XML
        self.card_searcher = None if is_mpcfill else ScryfallCardSearcher(options)
        related_cards = RelatedCards(self.card_searcher) if options.tokens and self.card_searcher is not None else None
        super().__init__(format, related_cards=related_cards)

    def create_image_repository(self) -> ImageRepositoryLike[Card]:
        if self.deck_format == MTGDeckFormats.MPCFILL_XML:
            return cast(ImageRepositoryLike[Card], MPCFillImageRepository(
                ImageCacheAdapter(f'{GAME_NAME}/mpcfill'), MPCFillImageSearcher(),
            ))
        assert self.card_searcher is not None
        return cast(ImageRepositoryLike[Card], CachedImageRepository(
            ImageCacheAdapter(f'{GAME_NAME}/scryfall/{self.options.image_cache_key()}'),
            ScryfallImageSearcher(self.options, self.card_searcher),
        ))

    async def run(self, decklist: str | Path) -> None:
        if self.deck_format == MTGDeckFormats.MPCFILL_XML:
            async with self.execution_scope():
                deck = await self._prepare_deck(decklist)
                if not all(isinstance(card, MPCFillCard) for card in deck.cards):
                    raise TypeError('MPCFill requires artwork-slot cards')
                await download_deck(cast(Deck[MPCFillCard], deck),
                                    cast(ImageRepositoryLike[MPCFillCard], self.image_repository))
        else:
            await super().run(decklist)
