from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class EgmanDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^\s*(?P<quantity>\d+)\s+(?P<id>[A-Z0-9]+-\d+)\s+(?P<name>.+?)\s*$') # '{quantity} {card number} {name}'
