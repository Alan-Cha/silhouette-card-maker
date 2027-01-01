from asyncio import to_thread
from io import BytesIO
from urllib.parse import quote

from httpx import HTTPStatusError
from PIL import Image

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageSearcherAdapter import ImageSearcher
from plugins.abstraction_base.infrastructure.ImageManipulation import prepare_for_image_manipulation, validate_image_bytes
from plugins.abstraction_base.infrastructure.WebRequest import decode_json_response
from plugins.mtg.domain.MTGCard import MTGCard
from plugins.mtg.domain.ScryfallLanguage import ScryfallLanguage
from plugins.mtg.infrastructure.ScryfallLanguageMapping import to_scryfall_api_lang
from plugins.mtg.domain.ScryfallOptions import ScryfallOptions
from plugins.mtg.infrastructure.ScryfallCardSearcher import ScryfallCardSearcher, API_URL
from plugins.mtg.infrastructure.ScryfallWebRequest import request_scryfall

DOUBLE_SIDED_LAYOUTS = {'transform', 'modal_dfc', 'double_faced_token', 'reversible_card', 'meld'}

def _meld_half(image, part_index):
    with image:
        width, height = image.size
        half_height = height // 2
        box = (0, half_height, width, height) if part_index == 0 else (0, 0, width, half_height)
        with image.crop(box).rotate(-90, expand=True).resize((width, height), Image.Resampling.LANCZOS) as cropped:
            with BytesIO() as buffer:
                cropped.save(buffer, format='PNG')
                return buffer.getvalue()


class ScryfallImageSearcher(ImageSearcher[MTGCard]):
    def __init__(self, options: ScryfallOptions, card_searcher: ScryfallCardSearcher):
        self.options = options
        self.card_searcher = card_searcher

    async def fetch_image(self, printing, face):
        langs = list(self.options.prefer_langs)
        if ScryfallLanguage.ENGLISH not in langs:
            langs.append(ScryfallLanguage.ENGLISH)
        set_code = quote(str(printing['set']), safe='')
        number = quote(str(printing['collector_number']), safe='')
        for index, lang in enumerate(langs):
            # Preserve the original endpoint for English, and API language codes for other languages.
            code = '' if lang == ScryfallLanguage.ENGLISH else to_scryfall_api_lang(lang)
            url = f'{API_URL}/{set_code}/{number}/{code}'
            params = {'format': 'image', 'version': 'png'}
            if face == CardFace.BACK:
                params['face'] = 'back'  # CardFace.BACK.value is "reverse", not Scryfall's API value.
            try:
                return (await request_scryfall(url, params)).content
            except HTTPStatusError as error:
                if error.response.status_code != 404 or index == len(langs) - 1:
                    raise
                print(f'Language "{lang.value}" not available for {set_code}/{number}, '
                      f'falling back to "{langs[index + 1].value}".')

    async def fetch_meld_back(self, printing):
        parts = printing.get('all_parts') or []
        result = next((part for part in parts if part['component'] == 'meld_result'), None)
        halves = [part for part in parts if part['component'] == 'meld_part']
        if result is None or len(halves) != 2 or result['name'] == printing['name']:
            return None
        index = next((index for index, part in enumerate(halves) if part['name'] == printing['name']), -1)
        if index < 0:
            return None
        result_printing = decode_json_response(await request_scryfall(result['uri']), result['uri'])
        data = (await request_scryfall(result_printing['image_uris']['png'])).content
        image = prepare_for_image_manipulation(data)
        return await to_thread(_meld_half, image, index)

    async def find_image_data(self, card: MTGCard, face: CardFace = CardFace.FRONT) -> bytes | None:
        try:
            if card.front_url or card.back_url:
                # Direct image sources take precedence over printing preferences.
                url = card.front_url if face == CardFace.FRONT else card.back_url
                if not url:
                    return None
                data = (await request_scryfall(url)).content
            else:
                printing = await self.card_searcher.resolve_printing(card)
                if face == CardFace.BACK:
                    layout = printing.get('layout')
                    if layout not in DOUBLE_SIDED_LAYOUTS:
                        return None
                    data = (await self.fetch_meld_back(printing) if layout == 'meld'
                            else await self.fetch_image(printing, face))
                else:
                    data = await self.fetch_image(printing, face)

            if data:
                return await validate_image_bytes(data)
            print(f'Warning: empty image for {card.name} ({face.value})')
        except Exception as error:
            # A failed face must not discard a successful front or abort the remaining deck.
            print(f'Warning: no image for {card.name} ({face.value}): {error}')
        return None
