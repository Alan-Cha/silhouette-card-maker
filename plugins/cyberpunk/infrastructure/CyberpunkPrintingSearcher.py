from __future__ import annotations

from typing import Optional
from re import sub

from plugins.abstraction_base.domain.Card import Card
from plugins.cyberpunk.domain.CardPrinting import CardPrinting

from plugins.abstraction_base.infrastructure.WebRequest import perform_web_request, memoized_lookup

CYBERPUNK_API_URL_TEMPLATE = 'https://api.netdeck.gg/api/cards/cyberpunk?q=n:\"{CARD_NAME}\"&limit=60&offset=0'

from plugins.cyberpunk.application.PrintingResolverPort import PrintingResolverLike


class CyberpunkPrintingSearcher(PrintingResolverLike):
    async def find_printing(self, card: Card, print_number: str) -> Optional[CardPrinting]:

		# Replace whitespace with + (ex. 'V - Streetkid', 'Royce - Psycho on the Edge', 'T-Bug - Amateur Philosopher')
        slugified = sub(r'\s+', '+', card.name)
        
        url = CYBERPUNK_API_URL_TEMPLATE.format(CARD_NAME=slugified)

        async def lookup():
            response = await perform_web_request(url)
            return (response.json().get('items') or []) if response is not None else None

        cards = await memoized_lookup(('cyberpunk-printings', url), lookup)
        for entry in cards or []:
            number = (entry.get('print_number') or '').upper()
            if number and print_number.endswith(number):
                return CardPrinting(printing_id=entry.get('printing_id'), slug=entry.get('slug'))
