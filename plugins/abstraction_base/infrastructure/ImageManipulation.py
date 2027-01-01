from io import BytesIO
from asyncio import to_thread
from pathlib import Path

from PIL import Image
from filetype import guess

from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.ImageFile import image_file_stem

DEFAULT_IMAGE_EXTENSION = '.png'
DEFAULT_IMAGE_FORMAT = 'PNG'


def prepare_for_image_manipulation(card_art: bytes) -> Image.Image:
    return Image.open(BytesIO(card_art))


async def guess_file_extensions(data: bytes, default: str = DEFAULT_IMAGE_EXTENSION) -> str:
    """Infer the extension from the image bytes, not from a supplied name."""
    kind = guess(data)
    return f'.{kind.extension}' if kind else default


async def create_card_image(card_id: str | int, data: bytes) -> CardImage:
    extension = await guess_file_extensions(data)
    return CardImage._from_inferred_name(f'{image_file_stem(card_id)}{extension}', data)


async def normalize_card_image(card_id: str | int, image: CardImage | bytes) -> CardImage:
    """Infer metadata at ingress, or re-key already inferred immutable bytes."""
    if isinstance(image, CardImage):
        if image.is_canonical:
            filename = f'{image_file_stem(card_id)}{Path(image.filename).suffix}'
            return (image if filename == image.filename
                    else CardImage._from_inferred_name(filename, image.data))
        image = image.data
    return await create_card_image(card_id, image)


async def validate_image_bytes(data: bytes) -> bytes:
    def verify():
        with Image.open(BytesIO(data)) as image:
            image.verify()
    await to_thread(verify)
    return data
