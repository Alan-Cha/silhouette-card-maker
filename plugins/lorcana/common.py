import re
from enum import Enum


def remove_nonalphanumeric(s: str) -> str:
    return re.sub(r"[^\w]", "", s)


class Source(Enum):
    DREAMBORN = "dreamborn"
    LORCAST = "lorcast"


class DreambornLanguage(Enum):
    ENGLISH = "en"
    FRENCH = "fr"
    DEUTSCHE = "de"
    ITALIAN = "it"
    SPANISH = "es"
    JAPANESE = "ja"
