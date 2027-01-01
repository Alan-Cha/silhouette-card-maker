from plugins.abstraction_base.domain.Card import C
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.cyberpunk.domain.CardPrinting import CardPrinting
from plugins.cyberpunk.infrastructure.NetdeckCardLookup import lookup_printing_image_url


class CyberpunkImageSearcher(ImageSearcher[C]):
    async def find_image_data(self, card: C, face: CardFace = CardFace.FRONT) -> bytes | None:
        if face != CardFace.FRONT:
            return None
        if not isinstance(card.name, str):
            raise ValueError('A Cyberpunk printing requires a nonempty card slug')

        printing = CardPrinting(card.id, card.name)
        url = await lookup_printing_image_url(printing)
        if url is None:
            return None
        image = await self.download_image_data(url)
        if not image:
            # Signed artwork URLs may expire during a deck operation.
            url = await lookup_printing_image_url(printing, refresh=True)
            if url is not None:
                return await self.download_image_data(url)
        return image
