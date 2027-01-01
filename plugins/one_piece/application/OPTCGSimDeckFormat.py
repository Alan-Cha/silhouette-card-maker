from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class OPTCGSimDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d{1})x(?P<id>[A-Z0-9]+-\d+)$') # '{quantity}x{card number}'
