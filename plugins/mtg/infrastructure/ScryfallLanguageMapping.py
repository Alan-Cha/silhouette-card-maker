from plugins.mtg.domain.ScryfallLanguage import ScryfallLanguage

# Maps the printed code (enum value) to the Scryfall API language code
PRINTED_TO_API_LANG: dict[str, str] = {
    "en": "en",
    "sp": "es",
    "fr": "fr",
    "de": "de",
    "it": "it",
    "pt": "pt",
    "jp": "ja",
    "kr": "ko",
    "ru": "ru",
    "cs": "zhs",
    "ct": "zht",
    "ag": "grc",
    "ph": "ph",
}

def to_scryfall_api_lang(lang: ScryfallLanguage) -> str:
    return PRINTED_TO_API_LANG[lang.value]