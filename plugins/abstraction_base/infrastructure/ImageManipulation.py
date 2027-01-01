from io import BytesIO
from asyncio import to_thread
from pathlib import Path

from PIL import Image, ImageOps
from filetype import guess

from plugins.abstraction_base.domain.CardImage import CardImage
from plugins.abstraction_base.infrastructure.ImageFile import image_file_stem

DEFAULT_IMAGE_EXTENSION = '.png'
DEFAULT_IMAGE_FORMAT = 'PNG'


def prepare_for_image_manipulation(card_art: bytes) -> Image.Image:
    return Image.open(BytesIO(card_art))


class InvalidImageData(OSError):
    """A payload cannot be decoded as an image."""


def _validated_format(data: bytes) -> str | None:
    try:
        with Image.open(BytesIO(data)) as image:
            image.verify()
        # Some decoders (notably JPEG) do not verify the full pixel data.
        with Image.open(BytesIO(data)) as image:
            image.load()
            return image.format
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise InvalidImageData(f'Invalid image payload: {error}') from error


def _infer_extension(data: bytes, image_format: str | None,
                     default: str = DEFAULT_IMAGE_EXTENSION) -> str:
    # Retain filetype's existing extension aliases for cache compatibility.
    kind = guess(data)
    if kind:
        return f'.{kind.extension}'
    if image_format is None:
        return default
    preferred = {'JPEG': '.jpg', 'TIFF': '.tif'}.get(image_format)
    return preferred or next((ext for ext, name in Image.registered_extensions().items()
                              if name == image_format), default)


async def guess_file_extensions(data: bytes, default: str = DEFAULT_IMAGE_EXTENSION) -> str:
    """Infer image extension using the same detector as storage ingress."""
    def infer() -> str:
        try:
            with Image.open(BytesIO(data)) as image:
                return _infer_extension(data, image.format, default)
        except (OSError, ValueError, SyntaxError, Image.DecompressionBombError):
            return _infer_extension(data, None, default)
    return await to_thread(infer)


def create_card_image_sync(card_id: str | int, data: bytes) -> CardImage:
    """Validate and infer together; usable inside a locked disk transaction."""
    extension = _infer_extension(data, _validated_format(data))
    return CardImage._from_inferred_name(f'{image_file_stem(card_id)}{extension}', data)


async def create_card_image(card_id: str | int, data: bytes) -> CardImage:
    return await to_thread(create_card_image_sync, card_id, data)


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
    await to_thread(_validated_format, data)
    return data


async def prepare_portrait_image(data: bytes, *, rotation: int,
                                 output_format: str | None = None,
                                 exif_orientation: bool = False) -> bytes | None:
    """Rotate landscape artwork, preserving a provider's encoding choices."""
    if not data:
        return None

    def prepare(image: Image.Image) -> bytes:
        if image.width <= image.height and output_format is None:
            return data
        output = BytesIO()
        if image.width > image.height:
            with image.rotate(rotation, expand=True) as rotated:
                rotated.save(output, format=output_format or image.format or rotated.format or DEFAULT_IMAGE_FORMAT)
        else:
            image.save(output, format=output_format)
        return output.getvalue()

    def transform() -> bytes:
        with Image.open(BytesIO(data)) as image:
            if exif_orientation:
                with ImageOps.exif_transpose(image) as oriented:
                    return prepare(oriented)
            return prepare(image)
    return await to_thread(transform)
