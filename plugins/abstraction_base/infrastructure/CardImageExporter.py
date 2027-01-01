from asyncio import to_thread
from collections.abc import Callable, Iterable
from hashlib import sha256
from pathlib import Path

from plugins.abstraction_base.domain.Card import Card
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.ImageFile import get_face_directory, image_file_stem, portable_file_key, write_placement_images
from plugins.abstraction_base.infrastructure.ImageManipulation import normalize_card_image
from plugins.abstraction_base.infrastructure.StringManipulation import clean_file_name


PlacementStem = Callable[[Card, int, int], str]
PlacementPlan = list[list[str] | Exception]


def named_placement_stem(card: Card, placement: int, copy_number: int) -> str:
    """Historical concatenated physical-copy naming used by Arkham and KeyForge."""
    return f'{placement}{clean_file_name(str(card.name))}{copy_number}'


def _preferred_stems(card: Card, placement_stem: PlacementStem | None) -> list[str]:
    if card.front_image is None and card.back_image is None:
        return []
    if placement_stem is None:
        return [f'{placement}_{index}_{image_file_stem(card.id)}'
                for index, placement in enumerate(card.placements)]
    counts: dict[int, int] = {}
    stems = []
    for placement in card.placements:
        counts[placement] = counts.get(placement, 0) + 1
        stem = placement_stem(card, placement, counts[placement])
        if not stem or stem in ('.', '..') or clean_file_name(stem) != stem:
            raise ValueError('A placement filename must be a file stem')
        stems.append(stem)
    return stems


def plan_placement_stems(cards: Iterable[Card], placement_stem: PlacementStem | None = None) -> PlacementPlan:
    """Allocate names in deck order, including repeated references to a card."""
    plan: PlacementPlan = []
    preferred: list[tuple[int, Card, list[str]]] = []
    for index, card in enumerate(cards):
        try:
            stems = _preferred_stems(card, placement_stem)
            plan.append([])
            preferred.append((index, card, stems))
        except Exception as error:
            plan.append(error)
    reserved = {portable_file_key(stem) for _, _, stems in preferred for stem in stems}
    used: set[str] = set()
    for position, card, stems in preferred:
        allocated = []
        for index, stem in enumerate(stems):
            key = portable_file_key(stem)
            if key in used:
                digest = sha256(f'{card.id}\0{card.placements[index]}\0{index}\0{stem}'.encode()).hexdigest()[:12]
                candidate = f'{stem}__{digest}'
                suffix = 2
                while portable_file_key(candidate) in reserved or portable_file_key(candidate) in used:
                    candidate = f'{stem}__{digest}_{suffix}'
                    suffix += 1
                stem = candidate
            used.add(portable_file_key(stem))
            allocated.append(stem)
        plan[position] = allocated
    return plan


async def export_card_images(card: Card, output_path: Path, *,
                             placement_stem: PlacementStem | None = None,
                             stems: list[str] | Exception | None = None) -> None:
    """Export physical copies independently of artwork lookup and storage."""
    if stems is None:
        stems = plan_placement_stems([card], placement_stem)[0]
    if isinstance(stems, Exception):
        raise stems
    for face, image in ((CardFace.FRONT, card.front_image), (CardFace.BACK, card.back_image)):
        if image is None:
            continue
        image = await normalize_card_image(card.id, image)
        await to_thread(write_placement_images, get_face_directory(output_path, face), stems, image)
