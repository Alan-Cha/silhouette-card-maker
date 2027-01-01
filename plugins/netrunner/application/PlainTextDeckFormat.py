from re import compile

from plugins.netrunner.application.SetValidatedDeckFormat import SetValidatedDeckFormat

class PlainTextDeckFormat(SetValidatedDeckFormat):

    PATTERN = compile(r'^(?:(?P<quantity>\d+)x\s+)?(?P<name>.+?)(?:\s+)?(?:\((?P<set_name>.+)\))?\s*(?:[•●\s]+)?$') # '{Quantity}x {Name} ({Set})' where Quantity and Set are optional and the text is possibly followed by influence pips "•"
