from plugins.abstraction_base.application.URLDeckFormatAdapter import URLDeckFormat as BaseURLDeckFormat
from plugins.mtg.domain.MTGCard import MTGCard

class URLDeckFormat(BaseURLDeckFormat[MTGCard]):

    allow_multiple_urls = False
