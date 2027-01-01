from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class DigimonCardAppDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<id>[A-Z0-9]+-\d+)\s+(?P<name>.+?)\s+(?P<quantity>\d+)\s*$') # '{card code} {name} {quantity}'
