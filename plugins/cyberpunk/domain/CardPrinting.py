from dataclasses import dataclass


@dataclass(frozen=True)
class CardPrinting:
    """The printing identity and card reference used to retrieve its artwork."""
    printing_id: str | int
    slug: str

    def __post_init__(self):
        if (not isinstance(self.printing_id, (str, int))
                or isinstance(self.printing_id, bool) or not str(self.printing_id).strip()):
            raise ValueError('A Cyberpunk printing requires a valid identifier')
        if not isinstance(self.slug, str) or not self.slug.strip():
            raise ValueError('A Cyberpunk printing requires a nonempty card slug')
