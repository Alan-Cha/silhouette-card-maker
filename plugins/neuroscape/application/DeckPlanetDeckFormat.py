from re import compile

from plugins.abstraction_base.application.RegexDeckFormatAdapter import NamedRegexDeckFormat

class DeckPlanetDeckFormat(NamedRegexDeckFormat):

    PATTERN = compile(r'^(?P<quantity>\d+)\s+(?P<name>.+)\s+\[(.+)\]$') # '{Quantity} {Name} [{Card Set}]'

    uppercase_name = True
