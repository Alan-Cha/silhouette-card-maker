from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class DigimonMetaDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+) \((?P<id>[a-zA-Z0-9]+-\d+)\)$') # '{quantity} ({card code})'
