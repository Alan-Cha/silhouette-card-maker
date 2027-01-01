from asyncio import Semaphore, gather
from collections import defaultdict
from dataclasses import replace

from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.domain.Deck import Deck
from plugins.abstraction_base.application.ImageRepositoryPort import ImageRepositoryLike
from plugins.mtg.domain.MPCFillCard import MPCFillCard

MAX_WORKERS = 8


async def download_deck(deck: Deck[MPCFillCard], repository: ImageRepositoryLike[MPCFillCard]) -> None:
    # Group all targets by independent artwork ID, across both faces.
    targets: dict[str, list[tuple[MPCFillCard, CardFace]]] = defaultdict(list)
    for card in deck.cards:
        for face in (CardFace.FRONT, CardFace.BACK):
            source_id = card.artwork_id(face)
            if source_id:
                targets[source_id].append((card, face))

    if not targets:
        return

    semaphore = Semaphore(MAX_WORKERS)
    print(f'Fetching {len(targets)} images with {MAX_WORKERS} workers...')

    async def download_group(group: list[tuple[MPCFillCard, CardFace]]) -> bool:
        async with semaphore:
            representative, face = group[0]
            image = await repository.get_image(representative, face)
            if image is None:
                for card, target_face in group:
                    print(f'Warning: no image for slots {card.placements} ({card.name}, {target_face.value})')
                return False
            for card, target_face in group:
                target = replace(
                    card,
                    front_image=image if target_face == CardFace.FRONT else None,
                    back_image=image if target_face == CardFace.BACK else None,
                )
                # Reuse shared output naming and quantity/placement handling.
                await repository.save_image(target)
            return True

    results = await gather(*(download_group(group) for group in targets.values()))
    failed = results.count(False)
    if failed:
        print(f'Fetch finished with {failed} of {len(targets)} images missing.')
    else:
        print('Fetch complete.')
