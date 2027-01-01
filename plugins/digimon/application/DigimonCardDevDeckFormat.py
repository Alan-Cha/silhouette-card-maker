from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class DigimonCardDevDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+?)\s+(?P<id>[A-Z0-9]+-\d+)\s*$') # '{quantity} {name} {card code}'
