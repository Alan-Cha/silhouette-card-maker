from re import compile

from plugins.netrunner.application.SetValidatedDeckFormat import SetValidatedDeckFormat

class MarkdownDeckFormat(SetValidatedDeckFormat):

    PATTERN = compile(r'^(?:\* (?P<quantity>\d+)x )?\[(?P<name>.+)\]\((.+)\) _\((?P<set_name>.+)\)_.*$') # '* {Quantity}x [{Name}]({URL}) _({Set})_' where Quantity is optional to support identity cards
