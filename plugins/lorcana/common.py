from enum import Enum


class ImageServer(str, Enum):
    LORCAST = 'lorcast'
    DREAMBORN = 'dreamborn'

# The languages that Dreamborn has card images for. Not every card has an
# image in every language (e.g. Italian starts at set 3, and Japanese and
# Chinese only cover the first few sets).
class DreambornLanguage(str, Enum):
    ENGLISH  = 'en'
    FRENCH   = 'fr'
    GERMAN   = 'de'
    ITALIAN  = 'it'
    JAPANESE = 'ja'
    CHINESE  = 'zh'
