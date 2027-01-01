"""Inactive parser retained for possible future registration; not a CLI format."""
from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class TextDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s(?P<name>.+)$') # '{Quantity} {Name}'
