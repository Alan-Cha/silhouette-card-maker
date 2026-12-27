"""
Tests for the Pokemon plugin.
Tests deck format parsing and image fetching from the Limitless CDN, the
pokemontcg.io images CDN, and TCGdex.
"""
import os
import shutil
import tempfile

import pytest

from plugins.pokemon.deck_formats import DeckFormat, parse_deck, parse_limitless
from plugins.pokemon.limitless import (
    fetch_card_from_limitless,
    fetch_card_from_tcgdex,
    get_handle_card,
    limitless_card_numbers,
    normalize_card_number,
    request,
)

# --- Unit Tests for Deck Format Parsing ---

class TestLimitlessFormat:
    """Test Limitless format parsing."""

    def test_parse_limitless_basic(self):
        """Test parsing basic Limitless format."""
        deck_text = "1 Pikachu ex SVI 047\n3 Nest Ball SVI 181"

        parsed_cards = []
        def collect_card(index, name, set_id, card_no, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'set_id': set_id,
                'card_no': card_no,
                'quantity': quantity
            })

        parse_limitless(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['name'] == "Pikachu ex"
        assert parsed_cards[0]['set_id'] == "SVI"
        assert parsed_cards[0]['card_no'] == "047"
        assert parsed_cards[0]['quantity'] == 1
        assert parsed_cards[1]['name'] == "Nest Ball"
        assert parsed_cards[1]['quantity'] == 3

    def test_parse_limitless_skips_empty_lines(self):
        """Test that empty lines are skipped."""
        deck_text = "1 Pikachu ex SVI 047\n\n3 Nest Ball SVI 181"

        parsed_cards = []
        def collect_card(index, name, set_id, card_no, quantity):
            parsed_cards.append({'name': name})

        parse_limitless(deck_text, collect_card)

        assert len(parsed_cards) == 2

    def test_parse_limitless_multi_word_name(self):
        """Test parsing a card with a multi-word name including apostrophe."""
        deck_text = "4 Professor's Research SVI 189"

        parsed_cards = []
        def collect_card(index, name, set_id, card_no, quantity):
            parsed_cards.append({'name': name, 'set_id': set_id, 'card_no': card_no, 'quantity': quantity})

        parse_limitless(deck_text, collect_card)

        assert len(parsed_cards) == 1
        assert parsed_cards[0]['name'] == "Professor's Research"
        assert parsed_cards[0]['set_id'] == "SVI"
        assert parsed_cards[0]['card_no'] == "189"
        assert parsed_cards[0]['quantity'] == 4

    def test_parse_limitless_line_pattern(self):
        """Test that the Limitless line pattern matches correctly."""
        import re
        pattern = re.compile(r'^(\d+)\s(.+)\s(\S+)\s(\S+)$')

        assert pattern.match("1 Pikachu ex SVI 047")
        assert pattern.match("4 Professor's Research SVI 189")

        assert not pattern.match("")
        assert not pattern.match("Pikachu ex SVI 047")  # No quantity


class TestCardNumbers:
    """Test how card numbers are matched to Limitless and TCGdex numbers."""

    @pytest.mark.parametrize('set_id, card_number, expected', [
        ('SVI', '47', ['047']),
        ('SVI', '047', ['047']),
        ('CEL', '15A', ['15A']),
        # Promo numbers lose their letter prefix on Limitless
        ('SMP', 'SM60', ['SM60', '060']),
        ('SP', 'SWSH063', ['SWSH063', '063']),
        # Subset numbers keep their prefix, since "003" is another card in the set
        ('BRS', 'TG03', ['TG03', 'TG3']),
        ('CRZ', 'GG4', ['GG4', 'GG04']),
    ])
    def test_limitless_card_numbers(self, set_id, card_number, expected):
        assert limitless_card_numbers(set_id, card_number) == expected

    @pytest.mark.parametrize('card_number, expected', [
        ('4', '4'),
        ('004', '4'),
        ('swsh092', 'SWSH92'),
        ('TG03', 'TG3'),
        ('15a', '15A'),
        ('?', '?'),
    ])
    def test_normalize_card_number(self, card_number, expected):
        assert normalize_card_number(card_number) == expected


# --- Integration Tests for API and Image Fetching ---

@pytest.mark.integration
class TestLimitlessAPI:
    """Test Limitless CDN requests."""

    def test_limitless_cdn_availability(self):
        """Test that the Limitless CDN is available and responding."""
        # Pikachu ex from Scarlet & Violet base set
        response = request(
            "https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/SVI/SVI_047_R_EN_LG.png"
        )
        assert response.status_code == 200
        assert len(response.content) > 0


@pytest.mark.integration
class TestImageSources:
    """Test each image source that the plugin falls back to."""

    def test_limitless_promo_number(self):
        """Promo numbers such as "SM60" are found without their prefix."""
        assert fetch_card_from_limitless('SMP', 'SM60')

    def test_limitless_trainer_gallery_number(self):
        """Trainer Gallery numbers such as "TG03" are found without leading zeros."""
        assert fetch_card_from_limitless('BRS', 'TG03')

    def test_limitless_pocket(self):
        """Pokemon Pocket cards come from the Limitless Pocket CDN."""
        assert fetch_card_from_limitless('A1', '94')

    def test_tcgdex(self):
        """TCGdex finds cards by name and number."""
        assert len(fetch_card_from_tcgdex('Charmander', 'SWSH092')) > 0

    def test_tcgdex_no_match(self):
        with pytest.raises(Exception, match='No results found on TCGdex'):
            fetch_card_from_tcgdex('Charmander', '9999')


@pytest.mark.integration
class TestFullFetchWorkflow:
    """Integration tests for the complete card fetching workflow."""

    @pytest.fixture
    def temp_dirs(self):
        """Create temporary directories for test output."""
        front_dir = tempfile.mkdtemp()
        yield front_dir
        shutil.rmtree(front_dir)

    def test_fetch_single_card(self, temp_dirs):
        """Test fetching a single Pokemon card."""
        front_dir = temp_dirs

        deck_text = "1 Pikachu ex SVI 047"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.LIMITLESS, handle_card)

        files = os.listdir(front_dir)
        assert len(files) >= 1

        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_with_quantity(self, temp_dirs):
        """Test fetching a card with quantity > 1."""
        front_dir = temp_dirs

        deck_text = "2 Pikachu ex SVI 047"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.LIMITLESS, handle_card)

        files = os.listdir(front_dir)
        assert len(files) == 2

        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_old_set_and_ptcgl_promo(self, temp_dirs):
        """Test cards from a pre-HGSS set and a Pokemon TCG Live promo set code."""
        front_dir = temp_dirs

        deck_text = "1 Zapdos BS 16\n1 Pecharunt PR-SV 149\n1 Pikachu A1 94"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.LIMITLESS, handle_card)

        files = os.listdir(front_dir)
        assert len(files) == 3
