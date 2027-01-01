"""Pure Archon Arcana reference interpretation shared by parsing and lookup."""
from re import IGNORECASE, compile, sub
from unicodedata import combining, normalize as normalize_unicode
from urllib.parse import unquote

URL_PATTERN = compile(r'^https?://', IGNORECASE)
# Stop at '?' or '#' so a pasted URL's query string or fragment isn't swept into the title.
WIKI_PATH_PATTERN = compile(r'/wiki/([^?#]+)')

# Archon Arcana page titles use typographic characters. Map common ASCII input to them,
# e.g. AEmber Imp -> Æmber Imp, Nature's Call -> Nature’s Call, Shae "Cloudkicker" -> Shae “Cloudkicker”.
LIGATURE_PATTERN = compile(r'AE(?=[a-z])')
DOUBLE_QUOTE_PATTERN = compile(r'"([^"]*)"')
ASCII_APOSTROPHE_TRANSLATION = str.maketrans({"'": '\u2019'})
# Fold those typographic characters back to ASCII so different spellings compare equal.
TYPOGRAPHIC_TRANSLATION = str.maketrans({'\u2019': "'", '\u201c': '"', '\u201d': '"'})

def normalize_title(title: str) -> str:
    # MediaWiki treats spaces and underscores as equivalent and is case-insensitive on the first letter.
    normalized = sub(r'[\s_]+', ' ', title).strip().lower()
    # Strip accents (Gĕzdrutyŏ -> gezdrutyo) and fold typographic variants so spellings compare equal.
    normalized = ''.join(c for c in normalize_unicode('NFKD', normalized) if not combining(c))
    return normalized.translate(TYPOGRAPHIC_TRANSLATION).replace('\u00e6', 'ae')

def translate_special_characters(title: str) -> str:
    # Convert ASCII input into the typographic characters used in Archon Arcana page titles.
    title = LIGATURE_PATTERN.sub('\u00c6', title)              # AEmber -> Æmber (lowercase "ae" is left alone)
    title = DOUBLE_QUOTE_PATTERN.sub('\u201c\\1\u201d', title) # "Cloudkicker" -> “Cloudkicker”
    return title.translate(ASCII_APOSTROPHE_TRANSLATION)       # Nature's -> Nature’s

def entry_to_title(entry: str) -> str:
    entry = entry.strip()

    if URL_PATTERN.match(entry):
        match = WIKI_PATH_PATTERN.search(entry)
        title = match.group(1) if match else entry.rsplit('/', 1)[-1]
        return unquote(title).replace('_', ' ').strip()

    return entry


def is_reference_line(line: str) -> bool:
    line = line.strip()
    return bool(line) and not line.startswith(('#', '//'))
