"""
Tests for the Gundam plugin.
Tests deck format parsing and image fetching.
"""
import os
import shutil
import tempfile

import pytest

from plugins.gundam.deck_formats import (
    DeckFormat,
    parse_deck,
    parse_deckplanet,
    parse_egman,
    parse_exburst,
    parse_limitless,
)
from plugins.gundam.gundam import (
    CARD_ART_URL_TEMPLATE,
    get_handle_card,
    request_bandai,
    to_image_card_number,
)

# --- Unit Tests for Deck Format Parsing ---

class TestDeckplanetFormat:
    """Test DeckPlanet format parsing."""

    def test_parse_deckplanet(self):
        """Test parsing DeckPlanet format."""
        deck_text = """2 Guntank [GD01-008]
4 Gundam (MA Form) [ST01-002]
4 Demi Trainer [ST01-008]"""

        parsed_cards = []
        def collect_card(index, card_number, quantity):
            parsed_cards.append({
                'index': index,
                'card_number': card_number,
                'quantity': quantity
            })

        parse_deckplanet(deck_text, collect_card)

        assert len(parsed_cards) == 3
        assert parsed_cards[0]['card_number'] == "GD01-008"
        assert parsed_cards[0]['quantity'] == 2
        assert parsed_cards[1]['card_number'] == "ST01-002"


class TestLimitlessFormat:
    """Test Limitless TCG format parsing."""

    def test_parse_limitless(self):
        """Test parsing Limitless TCG format."""
        deck_text = """4 Dopp GD01-039
4 Zaku Ⅰ ST03-007
3 Guntank GD01-008"""

        parsed_cards = []
        def collect_card(index, card_number, quantity):
            parsed_cards.append({
                'index': index,
                'card_number': card_number,
                'quantity': quantity
            })

        parse_limitless(deck_text, collect_card)

        assert len(parsed_cards) == 3
        assert parsed_cards[0]['card_number'] == "GD01-039"
        assert parsed_cards[0]['quantity'] == 4


class TestEgmanFormat:
    """Test Egman Events format parsing."""

    def test_parse_egman(self):
        """Test parsing Egman Events format."""
        deck_text = """4 GD01-039 Dopp
4 ST03-007 Zaku I | MS-05
4 GD01-035 Zaku II | MS-06"""

        parsed_cards = []
        def collect_card(index, card_number, quantity):
            parsed_cards.append({
                'index': index,
                'card_number': card_number,
                'quantity': quantity
            })

        parse_egman(deck_text, collect_card)

        assert len(parsed_cards) == 3
        assert parsed_cards[0]['card_number'] == "GD01-039"
        assert parsed_cards[1]['card_number'] == "ST03-007"


class TestExburstFormat:
    """Test ExBurst format parsing."""

    def test_parse_exburst(self):
        """Test parsing ExBurst format."""
        deck_text = """4 x ST04-008
4 x ST01-005
4 x GD01-059"""

        parsed_cards = []
        def collect_card(index, card_number, quantity):
            parsed_cards.append({
                'index': index,
                'card_number': card_number,
                'quantity': quantity
            })

        parse_exburst(deck_text, collect_card)

        assert len(parsed_cards) == 3
        assert parsed_cards[0]['card_number'] == "ST04-008"
        assert parsed_cards[0]['quantity'] == 4

    def test_parse_exburst_alternate_print(self):
        """Test that ExBurst alternate print suffixes ('-ALT1', ...) are kept."""
        deck_text = """4 x GD02-079-ALT1
2 x ST01-001"""

        parsed_cards = []
        def collect_card(index, card_number, quantity):
            parsed_cards.append(card_number)

        parse_exburst(deck_text, collect_card)

        assert parsed_cards == ["GD02-079-ALT1", "ST01-001"]


class TestImageCardNumber:
    """Test mapping decklist card numbers to official image names."""

    def test_promo_suffix_maps_to_p1(self):
        assert to_image_card_number('ST03-003_PR') == 'ST03-003_p1'
        assert to_image_card_number('ST03-003_pr') == 'ST03-003_p1'

    def test_exburst_alt_suffix_maps_to_same_number(self):
        assert to_image_card_number('GD02-079-ALT1') == 'GD02-079_p1'
        assert to_image_card_number('ST01-001-ALT8') == 'ST01-001_p8'

    def test_other_numbers_unchanged(self):
        assert to_image_card_number('ST03-003') == 'ST03-003'
        assert to_image_card_number('GD01-024_p1') == 'GD01-024_p1'
        # DeckPlanet '_PR2' and higher are deliberately not mapped
        assert to_image_card_number('GD01-024_PR2') == 'GD01-024_PR2'


# --- Integration Tests for API and Image Fetching ---

@pytest.mark.integration
class TestGundamAPI:
    """Test Gundam API requests."""

    def test_gundam_api_availability(self):
        """Test that Gundam card images are available."""
        # Test with a known card number
        response = request_bandai("https://www.gundam-gcg.com/en/images/cards/card/ST01-001.webp")
        assert response.status_code == 200


@pytest.mark.integration
class TestFullFetchWorkflow:
    """Integration tests for the complete card fetching workflow."""

    @pytest.fixture
    def temp_dirs(self):
        """Create temporary directories for test output."""
        front_dir = tempfile.mkdtemp()
        yield front_dir
        shutil.rmtree(front_dir)

    def test_fetch_single_card_deckplanet(self, temp_dirs):
        """Test fetching a single card using DeckPlanet format."""
        front_dir = temp_dirs

        # Use a very small decklist - just 1 card
        deck_text = "1 Gundam [ST01-001]"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.DECKPLANET, handle_card)

        # Check that at least one image was created
        files = os.listdir(front_dir)
        assert len(files) >= 1

        # Verify image file has content (> 0 bytes)
        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_single_card_exburst(self, temp_dirs):
        """Test fetching a single card using ExBurst format."""
        front_dir = temp_dirs

        deck_text = "1 x ST01-001"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.EXBURST, handle_card)

        files = os.listdir(front_dir)
        assert len(files) >= 1

        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_promo_card_deckplanet(self, temp_dirs):
        """Test fetching a DeckPlanet promo ('_PR') card saves a .webp image."""
        front_dir = temp_dirs

        deck_text = "2 Geara Zulu [ST03-003_PR]"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.DECKPLANET, handle_card)

        files = sorted(os.listdir(front_dir))
        assert files == ['1ST03-003_PR1.webp', '1ST03-003_PR2.webp']

    # Each case pairs a decklist line with the official image of the print it should download.
    @pytest.mark.parametrize('deck_format, deck_line, official_number', [
        # DeckPlanet, card with three alternate prints
        (DeckFormat.DECKPLANET, '1 Wing Gundam Zero [GD01-024_PR]', 'GD01-024_p1'),
        # ExBurst
        (DeckFormat.EXBURST, '1 x GD02-079-ALT1', 'GD02-079_p1'),
        (DeckFormat.EXBURST, '1 x ST01-001-ALT8', 'ST01-001_p8'),
    ])
    def test_fetch_alternate_print(self, temp_dirs, deck_format, deck_line, official_number):
        """Test that an alternate print downloads the matching official image."""
        front_dir = temp_dirs

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_line, deck_format, handle_card)

        files = os.listdir(front_dir)
        assert len(files) == 1

        expected = request_bandai(CARD_ART_URL_TEMPLATE.format(card_number=official_number)).content
        with open(os.path.join(front_dir, files[0]), 'rb') as f:
            assert f.read() == expected

    def test_fetch_unmapped_deckplanet_alternate_print(self, temp_dirs):
        """Test that DeckPlanet '_PR2' and higher fail instead of downloading a guessed print."""
        front_dir = temp_dirs

        handle_card = get_handle_card(front_dir)
        parse_deck('1 Wing Gundam Zero [GD01-024_PR2]', DeckFormat.DECKPLANET, handle_card)

        assert os.listdir(front_dir) == []
