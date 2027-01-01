from re import compile

from plugins.netrunner.application.SetValidatedDeckFormat import SetValidatedDeckFormat

class bbCodeDeckFormat(SetValidatedDeckFormat):

    IDENTITY_PATTERN = compile(r'\[url=(https://netrunnerdb.com/en/card/\d+)\](?P<name>.+)\[/url\] \((?P<set_name>.+)\).*') # '[url={URL}]{Name}[/url] ({Set})'
    PATTERN          = compile(r'(?P<quantity>\d+)x \[url=(https://netrunnerdb.com/en/card/\d+)\](?P<name>.+)\[/url\] \[i\]\((?P<set_name>.+)\)\[/i\].*') # '{Quantity}x [url={URL}]{Name}[/url] [i]({Set})[/i]'

    def match_entry(self, entry):
        return self.PATTERN.match(entry) or self.IDENTITY_PATTERN.match(entry)
