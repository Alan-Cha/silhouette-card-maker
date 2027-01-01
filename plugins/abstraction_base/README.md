# Plugin abstraction baseline

The baseline supplies the shared application, domain, and infrastructure
logic for the game plugins. Game-specific parsing, card fields, printing and
face selection, and provider APIs remain in their respective plugins.

## Layers, interfaces, adapters, and composition

- **Domain**: card/deck models, quantity and identity rules, pure normalization.
  No domain module imports application, infrastructure, or composition.
- **Application**: use cases, entry processing, parser templates, and consumer-owned
  interfaces. Application services depend on interfaces and domain types.
- **Infrastructure**: HTTP, filesystem, cache, export, provider protocol translation,
  and executable CLI adapters. It implements the interfaces required by consumers.
- **Composition**: `plugins/<game>/bootstrap.py` registers formats and wires
  concrete providers into the use case. Each game's bootstrap is its single
  registration entry point. `application/fetch.py` remains an executable
  inbound CLI entry point, not an application service.

A **port is an interface**, expressed using a Python Protocol; it specifies what
the consumer needs. An **adapter is an implementation**, which may provide reusable
algorithms and internal hooks as well as implementing a port. A port does not
mirror the adapter's helper methods. Required async methods on the principal
protocols are abstract for explicit inheritors, while unrelated structural
implementations can satisfy the same contracts.

| Consumer-owned interface | Implementation / adapter |
| --- | --- |
| application/GamePluginPort | application/GamePlugin.py (application service) |
| application/DeckFormatPort | DeckFormat, RegexDeckFormat, NamedRegexDeckFormat, URLDeckFormat |
| application/DeckSearcherPort | DeckSearcher, JSONDeckSearcher, MTGDeckSearcher |
| application/DecklistReaderPort | infrastructure/DecklistReader.read_decklist (structural callable) |
| application/ImageRepositoryPort | CachedImageRepository, MPCFillImageRepository |
| application/PluginRegistration | ConfiguredGamePlugin (composition) |
| bootstrap/FormatFactoryLike | Format classes, BoundFormat (composition) |
| infrastructure/ImageSearcherPort | ImageSearcher, DirectImageSearcher, specialized searchers |
| infrastructure/ImageCachePort | ImageCacheAdapter |

ImageSearcherPort and ImageCachePort stay in infrastructure because their
consumer is CachedImageRepository. Game-specific metadata interfaces live
in the corresponding application layer, not in a universal metadata port.

## Registering a game

Register a game in its composition root. For a plain text format:

```python
from enum import Enum
from re import compile

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat
from plugins.abstraction_base.domain.Card import Card

class ExampleDeckFormat(NamedRegexDeckFormat):
    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+)$')

class ExampleFormats(str, Enum):
    TEXT = 'text'

class ExamplePlugin(ConfiguredGamePlugin[Card]):
    game_name = 'example'
    deck_format_enum = ExampleFormats
    deck_formats = {ExampleFormats.TEXT: ExampleDeckFormat}
    image_searcher_factory = ExampleImageSearcher
```

Use enum members as keys and format classes or bound factories as values.
The composition root validates the registry against its enum, verifies that
each factory declares boolean `accepts_inline`, validates image source metadata,
and constructs the selected
parser and repository. There is no duplicate capability list. The pure
application `GamePlugin` accepts an actual parser, image repository, reader
callable and optional execution-scope factory, identity
resolver and related card provider. It can run without HTTP or filesystem dependencies.

For formats requiring a dependency, `bind_format()` binds factories rather
than sharing an instance across invocations:

```python
deck_formats = {
    ExampleFormats.URL: bind_format(
        URLDeckFormat, deck_searcher=ExampleDeckSearcher,
    ),
}
```

Import the shared `URLDeckFormat` from application/URLDeckFormatAdapter
when only the provider differs; create a subclass only to change parsing
behavior. For MTG and Arkham single-URL input, bind the constructor option
`allow_multiple_urls=lambda: False` alongside the searcher factory. No
separate single-URL subclass is needed. `BoundFormat` and its `FormatFactoryLike` contract both live in
the common composition root. `BoundFormat.accepts_inline` is derived from
the format class. Source selection
uses `MultiSourceGamePlugin` from the common bootstrap, declaring
`image_source_enum`, `default_image_source` and `image_searcher_factories`.
Registration is validated once before the selected source, parser and
repository are constructed. Format constructors must accept their declared
bound keyword arguments; bound dependency factories and all registered
image searcher factories must accept zero arguments. Signature inspection
does not invoke factories (and skips callables with no inspectable signature).
The selected parser and image searcher are checked structurally during
composition; constructor dependencies are validated by the consumers that
know their required operations. No nominal adapter inheritance is required.
Single-source registrations must not declare
source-selection metadata. The existing case-insensitive `--source` option comes from the CLI adapter's
registration metadata, not a concrete class test. Override
`create_image_repository()` only for specialized composition (MTG).

## Command-line entry points and deck input

Standard plugins use `create_fetch_command(ExamplePlugin)` and `run_cli(cli)`
from infrastructure/CommandLineAdapter. Custom Click commands use
`fetch_arguments(Formats)` and `execute_plugin(Plugin, path, format, ...)`
to retain game-specific options. Both use the format's inline capability,
UTF-8 console encoding, and shared source validation. Cache directories
are created only on the first write.

DecklistReader owns source resolution and decoding. `read_decklist(source,
allow_inline=True)` returns inline input unchanged or reads an existing file
once. An explicit Path denotes a file. URI-shaped strings, including quoted
YDKE URLs, are not probed as filesystem paths. Files accept UTF-8 with or
without BOM and BOM-marked UTF-16, normalize newlines, and reject invalid
encoding or NULs. `validate_decklist_source()` uses the same source rules
without reading the file.

## Deck preparation lifecycle

```text
read_decklist -> format.parse_decklist
  -> resolve_card_identities -> Deck.deduplicated
  -> get_related_cards -> merge additions if any
  -> get_card_images_for_deck -> save_deck
```

`prepare_deck()` prepares a deck without downloading images. `parse_deck()`
adds images; `run()` normally calls `parse_deck()` and then `save_deck()` so
a custom parse override remains effective. `get_related_cards(deck)`
returns only additional cards, and the base merges them when necessary.

Riftbound resolves missing card numbers before merging copies; failed
lookups retain their distinct original IDs and are not downloaded from a
number-based provider. MTG adds related tokens after the first merge.
MTG routes MPCFill to its specialized application workflow, which streams
grouped artwork through the repository interface with bounded concurrency
while preserving explicit slots and front/back pairing.
All these paths share the preparation pipeline.

For providers that resolve each entry independently (ArkhamDB and Archon
Arcana), declare `card_resolver = staticmethod(resolve_card)` on the
registration. Composition binds it to the existing asynchronous deck
identity hook, without a new interface or a plugin constructor override.
The configured `continue_on_card_error` policy applies to resolution,
artwork lookup and export; a cancellation is never treated as a tolerable
card failure. Deck-level resolvers (such as Riftbound) remain independent.

## Deck format adapters

- `DeckFormat`: override synchronous `iter_card_entries(text)` for JSON, XML,
  CSV, binary-decoded, or other structured inputs. Implement async
  `parse_entry(entry, index)` to turn an entry into a card, or return None
  to skip it. Indexes count accepted entries. Set
  `default_decklist_delimiter` for different separators.
- `NamedRegexDeckFormat`: configure PATTERN with named captures `quantity`,
  `name`, and/or `id`. The default extractor trims captures and builds an
  ordinary Card: quantity defaults to 1, ID defaults to the name, and a
  missing name stays None. Set `name_from_id` or `uppercase_name` when
  required by an existing format. Example:

  ```python
  class ExampleDeckFormat(NamedRegexDeckFormat):
      PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+)$')
  ```

  Specialized formats inherit `RegexDeckFormat[ConcreteCard]` and implement
  its abstract `extract_card(match, index)` hook. This removes the unsafe
  cast from an ordinary Card to an arbitrary subtype. Shared parsing
  matches each entry once. Optional `strip_entries`, `match_entry()` and
  async `validate_match()` support custom normalization, alternatives and
  provider validation. Positive quantities are enforced by Card.from_entry,
  not by a second regex-format option.
- `URLDeckFormat`: independently implements the deck-format port and
  receives a `DeckSearcherLike` in its constructor. The composition root
  binds the concrete provider. It loads multiple URL lines by default
  and rebases placements between decks. Remote extraction validates its own
  reference and returns an empty deck for an unsupported reference; multiple
  URL lines therefore no longer require a separate precheck. Pass
  `allow_multiple_urls=False` for MTG/Arkham-style single-URL validation
  with its distinct invalid-URL diagnostic. The existing async
  `is_url_for_deck` interface remains available for validation-only callers.
  DeckSearcher declares a tuple of
  compiled `URL_PATTERNS`; choose `match_mode` from `match` (default),
  `fullmatch` or `search` for the provider.
- `JSONDeckSearcher`: remote JSON providers declare URL_PATTERNS, an API_TEMPLATE containing `{deck_id}`, a synchronous
  `iter_card_entries(data)` and an async `parse_entry(entry, index)`.
  Override `request_for_match(match)` for a custom endpoint, headers or
  parameters; return (url, request_options). The shared implementation
  validates the URL, performs the HTTP request, and uses application/DeckEntryParser.parse_entries
  to map accepted rows. Provider-specific payload sections and selection
  rules stay in the provider.
- MPCFill XML retains its explicit slot parser because missing slots must
  not cause subsequent placements to shift.

The deck-format port requires `parse_decklist` and `accepts_inline`. Structured formats
implement the single abstract `parse_entry()` hook. Validation may be a
private or format-specific helper when needed; there is no separate baseline
validation/extraction dispatch. Both local and remote JSON formats use
`parse_entries()` from application/DeckEntryParser. It skips rows that return None or raise
`InvalidCardEntry`; other errors still propagate rather than silently
masking an unexpected provider or parser failure.

## Card domain

Specialized dataclasses inherit Card and add only game-specific fields.
Use `Card.from_entry(id=..., name=..., quantity=..., index=...)` (also available
on subclasses) to initialize images and generate one placement per copy.
The factory accepts a nonblank string or integer identity and a positive,
integral quantity (including numeric strings). Missing IDs, booleans,
nonintegral and nonpositive counts raise `InvalidCardEntry`.

For an identity that includes multiple printing/artwork attributes, use
`CardIdentity.card_id(display_name, *identity_parts)`. This is the original
MTG readable-stem plus 24-hex digest algorithm, with the same serialization.
Include every attribute that determines the artwork; do not use a card's
display name alone when different artwork can share it. MTG/MPCFill keys
are identical to the previous baseline.

The corrected identities include FAB pitch, Lorcana enchanted status,
Sorcery's selected variant ID and image URL, and Bushiroad's game plus
front/back image paths. These rules now live in their specialized domain
`from_card_data()` factories, as does SWU name/title identity. The exact
previous hash inputs and normalization remain unchanged. Repeated copies
of the same variant still merge; different variants remain separate.

`canonical_card_id()` compares numeric identifiers and equivalent strings
using the same string identity already used for image stems. Stored Card.id
and provider representations are unchanged. For mixed 1234 and "1234"
entries, deduplication keeps the first representative and merges placements.

Placements are the only stored copy count. Card.quantity is a read-only
property derived from their length, not a constructor parameter or
serialized dataclass field. Direct callers may construct
`Card(id=..., name=..., placements=[...])`; optional image fields default to
None and are keyword-only so subclasses can declare required fields normally.
All specialized cards use inherited/generated dataclass constructors.
Update placements rather than assigning quantity. Deck.deduplicated()
merges concrete Card instances in input order without mutating the source
deck. Use `dataclasses.replace` for updates that need a new card.

## Image searching, inference, and storage

CardImage contains only filename and data. No MIME type is stored and no
PNG conversion is forced.

All image searchers inherit ImageSearcher. Implement the abstract
`find_image_data(card, face=CardFace.FRONT)` hook to return artwork bytes, using `download_image_data(url,
fallback_url=...)`, `image_data_from_response()`, or `prepare_image_data()`
as appropriate. DirectImageSearcher provides declarative URL/fallback
templates, per-face URL hooks and an optional provider `request_policy`.
Image fallback validates each image candidate before accepting it.
Providers with their own retry or per-face error policies (MPCFill and
Scryfall) explicitly call `validate_image_bytes` within those policies.
All storage ingress is validated regardless; no extra validation flag is
needed on the base adapter. Provider-specific printing and face selection
stay in their providers. The shared asynchronous `prepare_portrait_image`
helper takes explicit rotation, encoding and EXIF options; Arkham's and
SWU's intentional PNG output, opposite rotation directions, and LOTR's
EXIF-aware pass-through semantics remain unchanged.

ImageManipulation.create_card_image(id, data) uses the same byte-based
extension inference implementation as guess_file_extensions. It validates
the bytes with Pillow
(verify and decode) before assigning a filename; undecodable payloads
raise `InvalidImageData` instead of being saved as PNG. The extension
helper uses Pillow's format when filetype cannot recognize a decodable
signature, retaining its legacy default only if no extension is found.
Inference happens once when newly downloaded or disk-read bytes enter
the repository. Already inferred immutable images can be
renamed for output without repeating detection. Directly constructed or
dataclass-replaced CardImage objects are treated as untrusted metadata
and inferred again. Named CardImage objects are created at the repository/storage boundary,
not by image searchers.

- CachedImageRepository.get_cache_identity(card, face) separates artwork
  identity from physical card identity. MPCFill uses one cache key for an
  artwork regardless of which card or face references it.
- ImageCacheAdapter finds the precise filename stem in the requested face
  directory without relying on extension. For multiple variants, the
  newest **valid** modification time wins, with name as a deterministic
  tie-breaker. Invalid variants are skipped so a valid older image can
  be reused. A legacy mislabelled valid file is repaired on retrieval.
  If no valid variant is found, retrieval returns a cache miss. Invalid
  originals stay untouched until a valid replacement is safely stored;
  an invalid download cannot replace a valid cache entry.
- `ImageCacheAdapter.save_cached_image(card_id, image, face)` takes an
  explicit artwork identity rather than deriving it from a potentially
  untrusted filename. Both CardImage and raw bytes are accepted. Cache
  directories are created on demand, not on construction. None is not a
  supported cache-write payload; invalid payload types raise TypeError.
- `ImageRepositoryLike.save_images(cards)` owns the batch allocation and
  reports one result per input card in input order (None on success, the
  exception on failure). CachedImageRepository computes the collision-safe
  plan before parallel export and delegates file persistence to
  CardImageExporter. The first occurrence keeps its historical stem; later
  collisions receive a deterministic digest suffix, with other preferred
  stems reserved first. Comparisons account for case and Unicode
  normalization; both faces receive identical allocated stems. Repeated
  references to the same card object are also allocated independently.
  Use save_images for a deck; save_image remains for individual streaming
  exports. No optional export-scope factory is needed. Allocation is
  scoped to a batch, not a global registry of unrelated exports.
- Cache identities are claimed lazily in `.identities/<face>/` within the
  cache namespace. Known sanitized-name, case, or Unicode-equivalent
  collisions receive separate stable physical stems. An untracked exact
  historical stem may be adopted by its first requesting identity; its
  original ownership cannot be established retrospectively. Differently
  cased or normalized untracked filenames are not adopted. Keep the
  ownership records alongside the cached artwork.
- Both stores use shared face-directory and atomic file-write functions.
  Same-stem reads, writes, repairs and stale-extension cleanup are
  serialized using local process advisory locks. Cooperating processes
  must use the same temporary directory; do not run older writers against
  the same cache simultaneously. Lock files remain outside artwork
  directories. After successful replacement, obsolete same-stem
  extensions are removed. Keep unrelated sidecars out of face directories.

### Filename sanitization

StringManipulation exports the exact cross-platform invalid-character regex
and `clean_file_name(name)`, which removes only those characters. It does
not normalize or transliterate names; accents, Japanese text, spaces and
allowed punctuation remain intact. This is distinct from `normalize_string`,
which is still used by providers with different identifier rules.

```python
from plugins.abstraction_base.infrastructure.StringManipulation import clean_file_name

clean_file_name('Éowyn: 日本語?')  # 'Éowyn 日本語'
```

At image storage boundaries, ImageFile.image_file_stem uses that cleaner.
For IDs that need cleaning, a stable hash suffix distinguishes IDs such as
A/B and AB. Empty or Windows-reserved stems also receive safe names. The
original card ID is not changed and provider requests continue to use it.
Valid existing stems remain unchanged. The cleaner itself is deliberately
character-only; it does not enforce platform-specific path-length limits,
reserved base names or trailing-dot/space rules.

## HTTP requests and session lifetime

Use native keywords with perform_web_request: method, headers, params,
json, and policy. RequestPolicy controls timeouts, redirects, retryable
statuses, network retries, delays, and error handling. The transport helper
accepts one URL. Artwork-aware fallbacks belong to ImageSearcher, which
retains the original method, payload, headers, and policy while choosing a
valid image. Default headers
are immutable. Default behavior remains no retries, no redirects, and a
75 ms successful-request delay (per request, not a global rate limiter).

Use `decode_json_response(response, request_url)` for HTTP response bodies
that are expected to contain JSON. Check for a missing response first when
the provider's request policy permits one. The decoder accepts valid JSON
regardless of the declared content type; malformed/empty/HTML responses
raise a contextual ValueError reporting status, content type and redirect
destination without response bodies, URL credentials or query parameters.
Payload schemas, provider fallbacks, status-error handling and request
policies remain the responsibility of the provider adapters. The decoder
also accepts the existing lazily imported Cloudscraper response for Master
Vault; its transport is unchanged. Local JSON decklists, cached ownership
records, HTML-embedded JSON and binary artwork do not use this decoder.

A request_session() scope lazily creates one HTTP client, reuses it for the
execution and nested calls, then closes it on exit even on errors. Direct
requests outside a scope use a short-lived client. Explicitly injected
clients remain caller-owned. Pass a client to `request_session(client=...)`
for an execution-wide injection or `perform_web_request(..., client=...)`
for an individual request. Nested scopes reuse the current client unless a
different client is explicitly supplied. No global HTTP client or enum-based
request dispatch remains.

`memoized_lookup(key, async_loader)` shares successful metadata results
within the current request_session. The use case receives the execution
scope from composition; it has no dependency on HTTP. Metadata memoization
belongs in the provider adapters rather than local format classes. Use a provider-specific tuple key
including all lookup parameters. None results and raised exceptions are
not cached, and no memoized state persists between executions. Outside a
request scope the loader runs normally. This avoids redundant Echoes
catalog, Netrunner set, FAB/SWU printing, Cyberpunk printing-list and SWUDB
card metadata lookups; image bytes are still stored by the image cache.
Scryfall retains its 429 retries, 30-second timeout, and provider delays;
MPCFill retains a 120-second timeout and its separate invalid-image retry
loop.
