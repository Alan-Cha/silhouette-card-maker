from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class TextDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+)\s+\((?P<id>.+)\)$') # '{Quantity} {Name} ({Card Number})'
