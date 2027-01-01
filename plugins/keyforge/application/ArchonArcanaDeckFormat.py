from collections.abc import Iterable, Iterator

from plugins.abstraction_base.application.DeckFormatAdapter import DeckFormat
from plugins.keyforge.application.CardReference import entry_to_title, is_reference_line, normalize_title
from plugins.keyforge.domain.KeyForgeCard import KeyForgeCard


def read_lines(decklist: str) -> Iterator[str]:
    for raw in decklist.splitlines():
        line = raw.strip()
        if is_reference_line(line):
            yield line


async def parse_count(entry: tuple[str, int], index: int) -> KeyForgeCard:
    reference, quantity = entry
    return KeyForgeCard.from_entry(id=normalize_title(entry_to_title(reference)),
                                   name=reference, quantity=quantity, index=index)


class ArchonArcanaDeckFormat(DeckFormat[KeyForgeCard]):
    def iter_card_entries(self, decklist: str) -> Iterable[tuple[str, int]]:
        counts: dict[str, tuple[str, int]] = {}
        for line in read_lines(decklist):
            key = normalize_title(entry_to_title(line))
            original, count = counts.get(key, (line, 0))
            counts[key] = (original, count + 1)
        return counts.values()

    async def parse_entry(self, entry: tuple[str, int], index: int) -> KeyForgeCard:
        return await parse_count(entry, index)
