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
    fetch_card_from_tcgdex,
    get_handle_card,
    limitless_card_id,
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


class TestLimitlessCardId:
    """Test undoing the Pokemon TCG Live changes that the Limitless export makes."""

    @pytest.mark.parametrize('set_id, card_number, expected', [
        # Cards that the export does not change
        ('SVI', '47', ('SVI', '47')),
        ('A1', '94', ('A1', '94')),
        ('HIF', '50', ('HIF', '50')),
        ('BRS', 'TG03', ('BRS', 'TG03')),
        # Promo sets with Pokemon TCG Live set codes
        ('PR-SV', '149', ('SVP', '149')),
        ('PR-SW', '63', ('SP', '63')),
        ('pr-sw', '63', ('SP', '63')),
        # Basic energy by Pokemon TCG Live ID
        ('Energy', '18', ('SUM', 'G')),
        ('Energy', '19', ('SUM', 'R')),
        ('Energy', '53', ('BRS', 'Y')),
        ('Energy', '99', ('Energy', '99')),
        # Gallery subsets
        ('BRS-TG', '3', ('BRS', 'TG3')),
        ('CRZ-GG', '44', ('CRZ', 'GG44')),
        ('LTR-RC', '1', ('LTR', 'RC1')),
        # Shiny vault cards numbered after the main set
        ('HIF', '118', ('HIF', 'SV49')),
        ('SHF', '180', ('SHF', 'SV107')),
    ])
    def test_limitless_card_id(self, set_id, card_number, expected):
        assert limitless_card_id(set_id, card_number) == expected


class TestCardNumbers:
    """Test how card numbers are matched to Limitless and TCGdex numbers."""

    @pytest.mark.parametrize('set_id, card_number, expected', [
        ('SVI', '47', ['047']),
        ('SVI', '047', ['047']),
        ('CEL', '15A', ['15A']),
        ('SUM', 'R', ['R']),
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

LIMITLESS_TCG = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/'
LIMITLESS_POCKET = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/pocket/'
POKEMONTCG = 'https://images.pokemontcg.io/'
TCGDEX = 'https://assets.tcgdex.net/en/'

# Each decklist line, and the image that the plugin should download for it.
# Covers every image source and every kind of card number in a Limitless export.
CARD_SOURCES = [
    # Limitless CDN, Pokemon TCG folder
    ('1 Pikachu ex SVI 47', LIMITLESS_TCG + 'SVI/SVI_047_R_EN_LG.png'),
    ('1 Mega Lucario ex MEG 77', LIMITLESS_TCG + 'MEG/MEG_077_R_EN_LG.png'),
    ('1 Fire Energy SVE 2', LIMITLESS_TCG + 'SVE/SVE_002_R_EN_LG.png'),
    ('1 Pecharunt SVP 149', LIMITLESS_TCG + 'SVP/SVP_149_R_EN_LG.png'),
    ('1 Pecharunt PR-SV 149', LIMITLESS_TCG + 'SVP/SVP_149_R_EN_LG.png'),
    ('1 Pikachu V PR-SW 63', LIMITLESS_TCG + 'SP/SP_063_R_EN_LG.png'),
    ('1 Charizard-GX SMP SM60', LIMITLESS_TCG + 'SMP/SMP_060_R_EN_LG.png'),
    ('1 Fire Energy Energy 19', LIMITLESS_TCG + 'SUM/SUM_R_R_EN_LG.png'),
    ('1 Octillery BRS-TG 3', LIMITLESS_TCG + 'BRS/BRS_TG3_R_EN_LG.png'),
    ('1 Octillery BRS TG03', LIMITLESS_TCG + 'BRS/BRS_TG3_R_EN_LG.png'),
    ('1 Mewtwo VSTAR CRZ-GG 44', LIMITLESS_TCG + 'CRZ/CRZ_GG44_R_EN_LG.png'),
    ('1 Charizard-GX HIF 118', LIMITLESS_TCG + 'HIF/HIF_SV49_R_EN_LG.png'),
    ('1 Charizard VMAX SHF 180', LIMITLESS_TCG + 'SHF/SHF_SV107_R_EN_LG.png'),
    # Limitless CDN, Pokemon TCG Pocket folder
    ('1 Pikachu A1 94', LIMITLESS_POCKET + 'A1/A1_094_EN_SM.webp'),
    ('1 Potion P-A 1', LIMITLESS_POCKET + 'P-A/P-A_001_EN_SM.webp'),
    # pokemontcg.io images CDN, for sets that the Limitless CDN does not host
    ('1 Zapdos BS 16', POKEMONTCG + 'base1/16_hires.png'),
    ('1 Torterra LV.X DPP 9', POKEMONTCG + 'dpp/DP09_hires.png'),
    # TCGdex, for cards that the CDNs miss, such as an unknown set code
    ('1 Charmander XYZ SWSH092', TCGDEX + 'swsh/swshp/SWSH092/high.png'),
]


@pytest.mark.integration
class TestImageSources:
    """Test that each kind of card is downloaded from the right image."""

    @pytest.fixture
    def front_dir(self):
        front_dir = tempfile.mkdtemp()
        yield front_dir
        shutil.rmtree(front_dir)

    @pytest.mark.parametrize('deck_text, expected_url', CARD_SOURCES)
    def test_card_source(self, front_dir, deck_text, expected_url):
        errors = []
        def handle_card(index, name, set_id, card_no, quantity):
            try:
                get_handle_card(front_dir)(index, name, set_id, card_no, quantity)
            except Exception as e:
                errors.append(e)

        parse_deck(deck_text, DeckFormat.LIMITLESS, handle_card)

        assert not errors
        files = os.listdir(front_dir)
        assert len(files) == 1
        with open(os.path.join(front_dir, files[0]), 'rb') as f:
            assert f.read() == request(expected_url).content

    def test_tcgdex_no_match(self):
        with pytest.raises(Exception, match='No results found on TCGdex'):
            fetch_card_from_tcgdex('Charmander', '9999')

    def test_unknown_card_is_reported(self, front_dir):
        with pytest.raises(Exception, match='Failed to fetch card'):
            get_handle_card(front_dir)(1, 'Not A Real Card', 'XYZ', '9999')
        assert os.listdir(front_dir) == []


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
