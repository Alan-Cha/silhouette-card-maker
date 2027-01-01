from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class DeckscapeDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)x\s+(?P<name>.+)$') # '{Quantity}x {Name}'

    uppercase_name = True
