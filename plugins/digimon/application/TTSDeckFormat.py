from re import compile
from ast import literal_eval

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class TTSDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<id>[a-zA-Z0-9]+-\d+)$') # '{card code}'

    
    def iter_card_entries(self, decklist):
        return literal_eval(decklist.strip())
