from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class UntapDeckFormat(NamedRegexDeckFormat):

    # '{quantity} {name} (DCG) ({card code})'
    # '{quantity} {name} [DCG] ({card code})'
    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+?)\s+(?:\(DCG\)|\[DCG\])\s+\((?P<id>[A-Z0-9]+-\d+)\)\s*$')
