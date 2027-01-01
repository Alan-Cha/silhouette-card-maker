from dataclasses import dataclass


@dataclass(frozen=True)
class CardPrinting:
    printing_id: str
    slug: str
