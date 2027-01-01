from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class EgmanDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<id>[A-Z0-9]+-\d+)\s+(?P<name>[^|]+)')  # '{Quantity} {Card Number} {Name}'
