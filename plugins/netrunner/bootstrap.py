from enum import Enum
from plugins.abstraction_base.bootstrap import bind_format
from plugins.netrunner.infrastructure.IsValidSet import is_valid_set
from plugins.abstraction_base.domain.Card import Card

from plugins.abstraction_base.bootstrap import ConfiguredGamePlugin
from plugins.netrunner.application.bbCodeDeckFormat import bbCodeDeckFormat
from plugins.netrunner.application.JintekiDeckFormat import JintekiDeckFormat
from plugins.netrunner.application.MarkdownDeckFormat import MarkdownDeckFormat
from plugins.netrunner.application.PlainTextDeckFormat import PlainTextDeckFormat
from plugins.netrunner.infrastructure.NROProxyImageSearcher import NROProxyImageSearcher

GAME_NAME = 'netrunner'

class NetrunnerDeckFormats(Enum):
    BBCODE     = 'bbcode'
    JINTEKI    = 'jinteki'
    MARKDOWN   = 'markdown'
    PLAIN_TEXT = 'plain_text'
    TEXT       = 'text'

class NetrunnerPlugin(ConfiguredGamePlugin[Card]):
    game_name = GAME_NAME
    deck_format_enum = NetrunnerDeckFormats
    image_searcher_factory = NROProxyImageSearcher
    deck_formats = {
        NetrunnerDeckFormats.BBCODE: bind_format(bbCodeDeckFormat, set_validator=lambda: is_valid_set),
        NetrunnerDeckFormats.JINTEKI: JintekiDeckFormat,
        NetrunnerDeckFormats.MARKDOWN: bind_format(MarkdownDeckFormat, set_validator=lambda: is_valid_set),
        NetrunnerDeckFormats.PLAIN_TEXT: bind_format(PlainTextDeckFormat, set_validator=lambda: is_valid_set),
        NetrunnerDeckFormats.TEXT: bind_format(PlainTextDeckFormat, set_validator=lambda: is_valid_set),
    }
