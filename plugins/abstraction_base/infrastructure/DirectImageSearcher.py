from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.abstraction_base.infrastructure.WebRequest import DEFAULT_REQUEST_POLICY, RequestPolicy


class DirectImageSearcher(ImageSearcher[C]):
    """Direct provider URLs; subclasses can compute the per-face URL if needed."""
    request_policy: RequestPolicy = DEFAULT_REQUEST_POLICY
    url_template: str | None = None
    fallback_url_template: str | None = None

    def __init__(self):
        if not (self.url_template or self.fallback_url_template or
                type(self).get_image_url is not DirectImageSearcher.get_image_url or
                type(self).get_fallback_url is not DirectImageSearcher.get_fallback_url):
            raise ValueError(f'{type(self).__name__}: configure an artwork URL or URL resolver')

    def get_image_url(self, card: C, face: CardFace) -> str | None:
        if face == CardFace.FRONT and self.url_template and card.id is not None:
            return self.url_template.format(card_id=card.id)
        return None

    def get_fallback_url(self, card: C, face: CardFace) -> str | None:
        if face == CardFace.FRONT and self.fallback_url_template and card.id is not None:
            return self.fallback_url_template.format(card_id=card.id)
        return None

    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        url = self.get_image_url(card, face)
        fallback = self.get_fallback_url(card, face)
        if not url and not fallback:
            return None
        return await self.download_image_data(url, fallback, policy=self.request_policy)
