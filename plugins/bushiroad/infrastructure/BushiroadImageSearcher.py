from __future__ import annotations


from plugins.bushiroad.domain.BushiroadCard import BushiroadCard
from plugins.abstraction_base.domain.CardFace import CardFace
from plugins.abstraction_base.infrastructure.DirectImageSearcher import DirectImageSearcher
from plugins.bushiroad.domain.BushiroadGame import BushiroadGameTitle


BUSHIROAD_GAME_IMAGE_URL_MAPPING = {
    BushiroadGameTitle.CARDFIGHT_VANGUARD: 'https://en.cf-vanguard.com/wordpress/wp-content/images/cardlist/{CARD_IMAGE}',
    BushiroadGameTitle.WEISS_SCHWARZ: 'https://en.ws-tcg.com/wordpress/wp-content/images/cardimages/{CARD_IMAGE}',
    BushiroadGameTitle.SHADOWVERSE_EVOLVE: 'https://en.shadowverse-evolve.com/wordpress/wp-content/images/cardlist/{CARD_IMAGE}',
    BushiroadGameTitle.GODZILLA: 'https://en.godzilla-cardgame.com/wordpress/wp-content/images/cardlist/{CARD_IMAGE}',
    BushiroadGameTitle.HOLOLIVE: 'https://en.hololive-official-cardgame.com/wp-content/images/cardlist/{CARD_IMAGE}',
    BushiroadGameTitle.PALWORLD: 'https://en.palworld-official-cardgame.com/wordpress/wp-content/images/cardlist/{CARD_IMAGE}'
}

class BushiroadImageSearcher(DirectImageSearcher[BushiroadCard]):

    def get_image_url(self, card: BushiroadCard, face: CardFace) -> str | None:

        image_url_template = BUSHIROAD_GAME_IMAGE_URL_MAPPING.get(card.bushiroad_game)

        if image_url_template is None:
            return None

        image_url = None
        match face:
            case CardFace.FRONT:
                image_url = image_url_template.format(CARD_IMAGE=card.front_image_url) if card.front_image_url else None
            case CardFace.BACK:
                image_url = image_url_template.format(CARD_IMAGE=card.back_image_url) if card.back_image_url else None

        return image_url
