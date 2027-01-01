from asyncio import to_thread
from pathlib import Path

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageFile import get_face_directory, write_placement_images
from plugins.abstraction_base.infrastructure.ImageManipulation import normalize_card_image


async def export_card_images(card: Card, output_path: Path) -> None:
    """Export physical copies; independent of artwork lookup and cache storage."""
    for face, image in ((CardFace.FRONT, card.front_image), (CardFace.BACK, card.back_image)):
        if image is None:
            continue
        image = await normalize_card_image(card.id, image)
        directory = get_face_directory(output_path, face)
        await to_thread(write_placement_images, directory, card.placements, image)
