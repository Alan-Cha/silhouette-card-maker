from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class ExBurstDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s+x\s+(?P<id>[A-Z0-9]+-\d+).*$') # '{Quantity} x {Card Number}'
