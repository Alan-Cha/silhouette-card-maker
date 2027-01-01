"""Composition helpers. Only this boundary constructs concrete dependencies."""
from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from enum import Enum
from functools import partial
from inspect import signature
from pathlib import Path
from typing import Any, ClassVar, Generic, Protocol, cast

from plugins.abstraction_base.application.DeckFormatPort import DeckFormatLike
from plugins.abstraction_base.application.GamePlugin import GamePlugin
from plugins.abstraction_base.application.ResolveDeckCards import resolve_deck_cards
from plugins.abstraction_base.application.ImageRepositoryPort import ImageRepositoryLike
from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.infrastructure.CachedImageRepository import CachedImageRepository
from plugins.abstraction_base.infrastructure.CardImageExporter import PlacementStem
from plugins.abstraction_base.infrastructure.DecklistReader import read_decklist
from plugins.abstraction_base.infrastructure.ImageCacheAdapter import ImageCacheAdapter
from plugins.abstraction_base.infrastructure.ImageSearcherPort import ImageSearcherLike
from plugins.abstraction_base.infrastructure.WebRequest import request_session


PROJECT_GAME_DIRECTORY = Path(__file__).resolve().parents[2] / 'game'


class PluginConfigurationError(ValueError):
    """Invalid plugin registration, before any network or filesystem effects."""


class FormatFactoryLike(Protocol[C]):
    """Composition contract for a parser factory and its declared capability."""

    @property
    def accepts_inline(self) -> bool:
        ...

    def __call__(self) -> DeckFormatLike[C]:
        ...


@dataclass(frozen=True)
class BoundFormat(Generic[C]):
    format_type: type[DeckFormatLike[C]]
    dependency_factories: Mapping[str, Callable[[], Any]]

    @property
    def accepts_inline(self) -> bool:
        return self.format_type.accepts_inline

    def validate(self) -> None:
        _validate_factory_arguments(self.format_type, **dict.fromkeys(self.dependency_factories))
        for name, dependency in self.dependency_factories.items():
            try:
                _validate_factory_arguments(dependency)
            except TypeError as error:
                raise TypeError(f'invalid dependency factory {name}: {error}') from error

    def __call__(self) -> DeckFormatLike[C]:
        factory = cast(Callable[..., DeckFormatLike[C]], self.format_type)
        return factory(**{name: create() for name, create in self.dependency_factories.items()})


def _validate_factory_arguments(factory: Callable[..., Any], **kwargs: Any) -> None:
    if not callable(factory):
        raise TypeError('Expected a callable factory')
    try:
        parameters = signature(factory)
    except (TypeError, ValueError):
        # Some built-in or extension factories do not expose a signature.
        return
    parameters.bind(**kwargs)


def bind_format(format_type: type[DeckFormatLike[C]], **dependencies: Callable[[], Any]) -> BoundFormat[C]:
    """Bind constructor dependencies without duplicating format capabilities."""
    return BoundFormat(format_type, dependencies)


class ConfiguredGamePlugin(GamePlugin[C]):
    """Public format-selection facade and application composition root."""
    game_name: ClassVar[str] = ''
    deck_format_enum: ClassVar[type[Enum] | None] = None
    # Heterogeneous registries (MTG) are validated at the composition boundary.
    deck_formats: ClassVar[Mapping[Enum, FormatFactoryLike[Any] | type[DeckFormatLike[Any]]]] = {}
    image_searcher_factory: ClassVar[Callable[[], ImageSearcherLike[Any]] | None] = None
    image_source_enum: ClassVar[type[Enum] | None] = None
    default_image_source: ClassVar[Enum | None] = None
    has_double_sided_cards = False
    continue_on_card_error = False
    card_resolver: ClassVar[Callable[[Any], Awaitable[Any]] | None] = None
    output_path: ClassVar[str | Path] = 'game'
    placement_stem: ClassVar[PlacementStem | None] = None

    @classmethod
    def validate_registration(cls) -> None:
        if not cls.game_name or not isinstance(cls.deck_format_enum, type) or not issubclass(cls.deck_format_enum, Enum):
            raise PluginConfigurationError(f'{cls.__name__}: game name and format enum are required')
        if set(cls.deck_formats) != set(cls.deck_format_enum):
            raise PluginConfigurationError(f'{cls.__name__}: format registry must cover the enum exactly')
        for factory in cls.deck_formats.values():
            if not callable(factory) or not isinstance(getattr(factory, 'accepts_inline', None), bool):
                raise PluginConfigurationError(f'{cls.__name__}: formats must declare accepts_inline')
            try:
                if isinstance(factory, BoundFormat):
                    factory.validate()
                else:
                    _validate_factory_arguments(factory)
            except TypeError as error:
                raise PluginConfigurationError(f'{cls.__name__}: invalid format factory: {error}') from error
        if cls.card_resolver is not None and not callable(cls.card_resolver):
            raise PluginConfigurationError(f'{cls.__name__}: card resolver must be callable')
        cls._validate_image_registration()

    @classmethod
    def _validate_image_registration(cls) -> None:
        if cls.image_source_enum is not None or cls.default_image_source is not None:
            raise PluginConfigurationError(f'{cls.__name__}: image source metadata requires MultiSourceGamePlugin')
        if cls.create_image_repository is ConfiguredGamePlugin.create_image_repository:
            if not callable(cls.image_searcher_factory):
                raise PluginConfigurationError(f'{cls.__name__}: image searcher factory is required')
            cls._validate_image_factory(cls.image_searcher_factory)

    @classmethod
    def _validate_image_factory(cls, factory: Callable[..., Any]) -> None:
        try:
            _validate_factory_arguments(factory)
        except TypeError as error:
            raise PluginConfigurationError(f'{cls.__name__}: invalid image searcher factory: {error}') from error

    def __init__(self, format: Enum | str, **use_case_options: Any):
        type(self).validate_registration()
        self._configure_use_case(format, **use_case_options)

    def _configure_use_case(self, format: Enum | str, **use_case_options: Any) -> None:
        """Construct dependencies after registration and source selection are validated."""
        assert self.deck_format_enum is not None
        self.deck_format = self.deck_format_enum(format)
        parser = self.create_deck_parser()
        if (not callable(getattr(parser, 'parse_decklist', None))
                or not isinstance(getattr(parser, 'accepts_inline', None), bool)):
            raise PluginConfigurationError(f'{type(self).__name__}: invalid deck parser')
        if parser.accepts_inline != self.supports_inline(self.deck_format):
            raise PluginConfigurationError(f'{type(self).__name__}: parser capability differs from registration')
        repository = self.create_image_repository()
        resolver = type(self).card_resolver
        if resolver is not None:
            use_case_options.setdefault('identity_resolver', partial(
                resolve_deck_cards, resolve=resolver, continue_on_card_error=self.continue_on_card_error))
        super().__init__(parser, repository, read_decklist,
                         execution_scope=request_session,
                         has_double_sided_cards=self.has_double_sided_cards,
                         continue_on_card_error=self.continue_on_card_error,
                         **use_case_options)

    def create_deck_parser(self) -> DeckFormatLike[C]:
        """Compose the selected parser; specialize only for per-invocation options."""
        return cast(DeckFormatLike[C], self.deck_formats[self.deck_format]())

    @classmethod
    def supports_inline(cls, format: Enum | str) -> bool:
        if cls.deck_format_enum is None:
            raise PluginConfigurationError(f'{cls.__name__}: format enum is required')
        return cls.deck_formats[cls.deck_format_enum(format)].accepts_inline

    def create_image_searcher(self) -> ImageSearcherLike[C]:
        factory = type(self).image_searcher_factory
        if factory is None:
            raise PluginConfigurationError(f'{type(self).__name__}: image searcher factory is required')
        return factory()

    def get_cache_namespace(self) -> str:
        return self.game_name

    def create_image_repository(self) -> ImageRepositoryLike[C]:
        searcher = self.create_image_searcher()
        if not callable(getattr(searcher, 'find_image_data', None)):
            raise PluginConfigurationError(f'{type(self).__name__}: invalid image searcher (find_image_data required)')
        return CachedImageRepository(
            ImageCacheAdapter(self.get_cache_namespace()), searcher,
            self.output_path, placement_stem=type(self).placement_stem,
        )


class MultiSourceGamePlugin(ConfiguredGamePlugin[C]):
    image_searcher_factories: ClassVar[Mapping[Enum, Callable[[], ImageSearcherLike[Any]]]] = {}

    @classmethod
    def _validate_image_registration(cls) -> None:
        if not isinstance(cls.image_source_enum, type) or not issubclass(cls.image_source_enum, Enum) or not isinstance(cls.default_image_source, cls.image_source_enum):
            raise PluginConfigurationError(f'{cls.__name__}: image sources and a valid default are required')
        if set(cls.image_searcher_factories) != set(cls.image_source_enum):
            raise PluginConfigurationError(f'{cls.__name__}: source registry must cover the enum exactly')
        for factory in cls.image_searcher_factories.values():
            cls._validate_image_factory(factory)

    def __init__(self, format: Enum | str, image_server: Enum | str | None = None, **use_case_options: Any):
        type(self).validate_registration()
        assert self.image_source_enum is not None
        self.image_server = self.image_source_enum(self.default_image_source if image_server is None else image_server)
        self._configure_use_case(format, **use_case_options)

    def get_cache_namespace(self) -> str:
        return f'{self.game_name}/{self.image_server.value}'

    def create_image_searcher(self) -> ImageSearcherLike[C]:
        return self.image_searcher_factories[self.image_server]()
