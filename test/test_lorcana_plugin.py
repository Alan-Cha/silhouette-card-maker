"""
Tests for the Lorcana plugin.
Tests deck format parsing and image fetching from Lorcast and Dreamborn.
"""
import os
import shutil
import tempfile
from io import BytesIO
from unittest.mock import MagicMock, patch

import pytest
import requests
from click.testing import CliRunner
from PIL import Image

from plugins.lorcana import dreamborn, fetch
from plugins.lorcana.common import DreambornLanguage, ImageServer
from plugins.lorcana.deck_formats import (
    CardVariant,
    DeckFormat,
    parse_deck,
    parse_dreamborn_list,
)
from plugins.lorcana.dreamborn import (
    DREAMBORN_CARDS_URL,
    fetch_image,
    request_dreamborn,
    search_printings,
    select_printing,
    split_name_and_title,
)
from plugins.lorcana.lorcast import (
    format_lorcast_query,
    get_handle_card,
    request_lorcast,
)

# --- Unit Tests for Deck Format Parsing ---

class TestDreambornFormat:
    """Test Dreamborn format parsing."""

    def test_parse_dreamborn_basic(self):
        """Test parsing basic Dreamborn format."""
        deck_text = """1 Elsa, Spirit of Winter
4 Magic Broom, Illuminary Keeper
2 Diablo - Obedient Raven"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 3
        assert parsed_cards[0]['name'] == "Elsa, Spirit of Winter"
        assert parsed_cards[0]['variant'] is None
        assert parsed_cards[0]['quantity'] == 1
        assert parsed_cards[1]['name'] == "Magic Broom, Illuminary Keeper"
        assert parsed_cards[1]['quantity'] == 4

    def test_parse_dreamborn_with_enchanted(self):
        """Test parsing Dreamborn format with enchanted marker."""
        deck_text = """1 Anna - True-Hearted *E*
2 Elsa, Spirit of Winter"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['name'] == "Anna - True-Hearted"
        assert parsed_cards[0]['variant'] == CardVariant.ENCHANTED
        assert parsed_cards[1]['variant'] is None

    def test_parse_dreamborn_with_epic_and_iconic(self):
        """Test parsing Dreamborn format with epic and iconic markers."""
        deck_text = """1 Max Goof - Rockin' Teen *EPIC*
1 Mickey Mouse - Brave Little Prince *ICONIC*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['name'] == "Max Goof - Rockin' Teen"
        assert parsed_cards[0]['variant'] == CardVariant.EPIC
        assert parsed_cards[1]['name'] == "Mickey Mouse - Brave Little Prince"
        assert parsed_cards[1]['variant'] == CardVariant.ICONIC

    def test_parse_dreamborn_with_epic_shorthand(self):
        """Test parsing Dreamborn format with the *EP* epic shorthand marker."""
        deck_text = """1 Max Goof - Rockin' Teen *EP*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 1
        assert parsed_cards[0]['name'] == "Max Goof - Rockin' Teen"
        assert parsed_cards[0]['variant'] == CardVariant.EPIC

    def test_parse_dreamborn_with_promo(self):
        """Test parsing Dreamborn format with promo marker."""
        deck_text = """1 Kuzco - Temperamental Emperor *PROMO*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 1
        assert parsed_cards[0]['name'] == "Kuzco - Temperamental Emperor"
        assert parsed_cards[0]['variant'] == CardVariant.PROMO

    def test_parse_dreamborn_with_shorthand_markers(self):
        """Test parsing Dreamborn format with single-letter variant markers."""
        deck_text = """1 Mickey Mouse - Brave Little Prince *I*
1 Kuzco - Temperamental Emperor *P*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['name'] == "Mickey Mouse - Brave Little Prince"
        assert parsed_cards[0]['variant'] == CardVariant.ICONIC
        assert parsed_cards[1]['name'] == "Kuzco - Temperamental Emperor"
        assert parsed_cards[1]['variant'] == CardVariant.PROMO

    def test_parse_dreamborn_with_specific_print(self):
        """Test parsing Dreamborn format with a specific-print marker (set only)."""
        deck_text = """1 Mickey Mouse - True Friend *P1*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 1
        assert parsed_cards[0]['name'] == "Mickey Mouse - True Friend"
        assert parsed_cards[0]['variant'] == "set:P1"

    def test_parse_dreamborn_with_specific_print_and_collector_number(self):
        """Test parsing Dreamborn format with a set + collector number marker."""
        deck_text = """1 Mickey Mouse - True Friend *P2-15*
1 Mickey Mouse - True Friend *P2-36*"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'variant': variant,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['variant'] == "set:P2 cn:15"
        assert parsed_cards[1]['variant'] == "set:P2 cn:36"

    def test_parse_dreamborn_with_x_quantity(self):
        """Test parsing Dreamborn format with 'x' in quantity."""
        deck_text = """4x Pete - Games Referee
3x Merlin, Goat"""

        parsed_cards = []
        def collect_card(index, name, variant, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'quantity': quantity
            })

        parse_dreamborn_list(deck_text, collect_card)

        assert len(parsed_cards) == 2
        assert parsed_cards[0]['name'] == "Pete - Games Referee"
        assert parsed_cards[0]['quantity'] == 4


# --- Unit Tests for Utility Functions ---

class TestUtilityFunctions:
    """Test utility functions."""

    def test_format_lorcast_query(self):
        """Test Lorcast query formatting."""
        query = format_lorcast_query("Elsa, Spirit of Winter", None)
        assert "+" in query
        assert "rarity:enchanted" not in query

        query_enchanted = format_lorcast_query("Anna - True-Hearted", CardVariant.ENCHANTED.value)
        assert "rarity:enchanted" in query_enchanted

        query_epic = format_lorcast_query("Max Goof - Rockin' Teen", CardVariant.EPIC.value)
        assert "rarity:epic" in query_epic

        query_iconic = format_lorcast_query("Mickey Mouse - Brave Little Prince", CardVariant.ICONIC.value)
        assert "rarity:iconic" in query_iconic

        query_print = format_lorcast_query("Mickey Mouse - True Friend", "set:P2 cn:15")
        assert "set:P2" in query_print
        assert "cn:15" in query_print


class TestDreambornNameSplitting:
    """Test splitting decklist names into the name and title that Dreamborn searches by."""

    def test_split_on_hyphen_separator(self):
        assert split_name_and_title("Diablo - Obedient Raven") == [("Diablo", "Obedient Raven")]

    def test_hyphens_inside_names_and_titles_are_kept(self):
        assert split_name_and_title("Tick-Tock - Ever-Present Pursuer") == [("Tick-Tock", "Ever-Present Pursuer")]
        assert split_name_and_title("Anna - True-Hearted") == [("Anna", "True-Hearted")]

    def test_commas_inside_names_are_kept_with_hyphen_separator(self):
        assert split_name_and_title("Fix-It Felix, Jr. - Pint-Sized Hero") == [("Fix-It Felix, Jr.", "Pint-Sized Hero")]

    def test_comma_separator_tries_every_split(self):
        assert split_name_and_title("Elsa, Spirit of Winter") == [
            ("Elsa", "Spirit of Winter"),
            ("Elsa, Spirit of Winter", ""),
        ]
        assert split_name_and_title("Fix-It Felix, Jr., Pint-Sized Hero") == [
            ("Fix-It Felix", "Jr., Pint-Sized Hero"),
            ("Fix-It Felix, Jr.", "Pint-Sized Hero"),
            ("Fix-It Felix, Jr., Pint-Sized Hero", ""),
        ]

    def test_no_separator(self):
        assert split_name_and_title("Tug-of-War") == [("Tug-of-War", "")]


def mock_dreamborn_search(results_by_params):
    """Mock request_dreamborn so a search returns the printings listed for its params."""
    def request(url, params=None):
        response = MagicMock()
        response.json.return_value = results_by_params.get(tuple(sorted(params.items())), [])
        return response

    return patch.object(dreamborn, 'request_dreamborn', side_effect=request)


class TestDreambornSearch:
    """Test searching Dreamborn with every possible name and title split."""

    def test_uses_the_split_that_matches(self):
        felix = [{'id': '005-196', 'name': 'Fix-It Felix, Jr.', 'title': 'Pint-Sized Hero'}]
        with mock_dreamborn_search({(('name', 'Fix-It Felix, Jr.'), ('title', 'Pint-Sized Hero')): felix}) as mock_request:
            assert search_printings("Fix-It Felix, Jr., Pint-Sized Hero") == felix
            assert mock_request.call_count == 3

    def test_name_without_title(self):
        besties = [{'id': '007-022', 'name': 'Besties, Assemble!', 'title': None}]
        with mock_dreamborn_search({(('name', 'Besties, Assemble!'),): besties}):
            assert search_printings("Besties, Assemble!") == besties

    def test_no_match_raises(self):
        with mock_dreamborn_search({}):
            with pytest.raises(ValueError, match="No card named"):
                search_printings("Elsa, Not a Real Title")

    def test_more_than_one_matching_split_raises(self):
        with mock_dreamborn_search({
            (('name', 'Magnificent'), ('title', 'Marvelous')): [{'id': 'a'}],
            (('name', 'Magnificent, Marvelous'),): [{'id': 'b'}],
        }):
            with pytest.raises(ValueError, match="more than one card"):
                search_printings("Magnificent, Marvelous")


ELSA_PRINTINGS = [
    {'id': '001-042', 'number': '42', 'setId': '001', 'rarity': 'legendary', 'language': 'en'},
    {'id': '001-207', 'number': '207', 'setId': '001', 'rarity': 'enchanted', 'language': 'en'},
    {'id': '009-043', 'number': '43', 'setId': '009', 'rarity': 'legendary', 'language': 'en'},
]

MICKEY_PRINTINGS = [
    {'id': '001-012', 'number': '12', 'setId': '001', 'rarity': 'common', 'language': 'en'},
    {'id': 'P1-025', 'number': '25/P1', 'setId': '001', 'rarity': 'promo', 'language': 'ja'},
    {'id': 'P2-015', 'number': '15/P2', 'setId': '001', 'rarity': 'promo', 'language': 'en'},
    {'id': 'P2/c90c', 'number': '36/P2', 'setId': '001', 'rarity': 'promo', 'language': 'en'},
]


class TestDreambornPrintingSelection:
    """Test choosing the printing that a decklist line asks for, or failing loudly."""

    def test_no_variant_uses_first_printing(self):
        assert select_printing("Elsa - Spirit of Winter", None, ELSA_PRINTINGS)['id'] == '001-042'

    def test_rarity_variant(self):
        assert select_printing("Elsa - Spirit of Winter", CardVariant.ENCHANTED.value, ELSA_PRINTINGS)['id'] == '001-207'

    def test_missing_rarity_variant_raises(self):
        with pytest.raises(ValueError, match="No printing"):
            select_printing("Elsa - Spirit of Winter", CardVariant.EPIC.value, ELSA_PRINTINGS)

    def test_normal_set_and_collector_number(self):
        assert select_printing("Elsa - Spirit of Winter", "set:1 cn:207", ELSA_PRINTINGS)['id'] == '001-207'
        assert select_printing("Elsa - Spirit of Winter", "set:9 cn:43", ELSA_PRINTINGS)['id'] == '009-043'

    def test_normal_set_does_not_match_promo_printings(self):
        with pytest.raises(ValueError, match="No printing"):
            select_printing("Mickey Mouse - True Friend", "set:1 cn:25", MICKEY_PRINTINGS)

    def test_promo_set_and_collector_number(self):
        assert select_printing("Mickey Mouse - True Friend", "set:P2 cn:15", MICKEY_PRINTINGS)['id'] == 'P2-015'
        assert select_printing("Mickey Mouse - True Friend", "set:P2 cn:36", MICKEY_PRINTINGS)['id'] == 'P2/c90c'

    def test_collector_number_must_match_exactly(self):
        # "5/P2" must not match "15/P2"
        with pytest.raises(ValueError, match="No printing"):
            select_printing("Mickey Mouse - True Friend", "set:P2 cn:5", MICKEY_PRINTINGS)

    def test_promo_set_only(self):
        assert select_printing("Mickey Mouse - True Friend", "set:P1", MICKEY_PRINTINGS)['id'] == 'P1-025'


def image_bytes():
    buffer = BytesIO()
    Image.new('RGB', (2, 3)).save(buffer, format='WEBP')
    return buffer.getvalue()


def mock_dreamborn_images(available_langs):
    """Mock request_dreamborn so only images in the listed languages exist."""
    def request(url, params=None):
        if any(f'/images/{lang}/' in url for lang in available_langs):
            response = MagicMock()
            response.content = image_bytes()
            return response
        raise requests.exceptions.HTTPError(response=MagicMock(status_code=404))

    return patch.object(dreamborn, 'request_dreamborn', side_effect=request)


class TestDreambornLanguageFallback:
    """Test the --prefer_lang priority list, which falls back to English like the MTG plugin."""

    def test_default_is_english(self):
        with mock_dreamborn_images(['en']) as mock_request:
            assert fetch_image('001-042', 'en', []) == image_bytes()
            assert '/images/en/' in mock_request.call_args.args[0]

    def test_falls_back_through_the_priority_list(self, capsys):
        with mock_dreamborn_images(['fr']) as mock_request:
            fetch_image('001-042', 'en', [DreambornLanguage.ITALIAN, DreambornLanguage.FRENCH])
            assert '/images/fr/' in mock_request.call_args.args[0]
        assert 'Language "it" not available for Dreamborn card 001-042, falling back to "fr".' in capsys.readouterr().out

    def test_falls_back_to_english(self, capsys):
        with mock_dreamborn_images(['en']) as mock_request:
            fetch_image('001-042', 'en', [DreambornLanguage.JAPANESE])
            assert '/images/en/' in mock_request.call_args.args[0]
        assert 'falling back to "en"' in capsys.readouterr().out

    def test_no_image_in_any_language_raises(self):
        with mock_dreamborn_images(['ja']):
            with pytest.raises(ValueError, match='Its language on Dreamborn is "ja"'):
                fetch_image('P1-025', 'ja', [])

    def test_other_http_errors_are_not_treated_as_missing(self):
        error = requests.exceptions.HTTPError(response=MagicMock(status_code=500))
        with patch.object(dreamborn, 'request_dreamborn', side_effect=error):
            with pytest.raises(requests.exceptions.HTTPError):
                fetch_image('001-042', 'en', [DreambornLanguage.FRENCH])


class TestFetchCli:
    """Test that --source and --prefer_lang choose the right image source."""

    @pytest.fixture
    def deck_path(self, tmp_path):
        path = tmp_path / 'deck.txt'
        path.write_text('1 Elsa - Spirit of Winter\n')
        return str(path)

    def run_cli(self, args):
        with patch.object(fetch, 'get_lorcast_handle_card') as lorcast, \
             patch.object(fetch, 'get_dreamborn_handle_card') as dreamborn_handle, \
             patch.object(fetch, 'parse_deck'), \
             patch.object(fetch, 'ensure_directory'):
            result = CliRunner().invoke(fetch.cli, args)
        return result, lorcast, dreamborn_handle

    def test_default_source_is_lorcast(self, deck_path):
        result, lorcast, dreamborn_handle = self.run_cli([deck_path, 'dreamborn'])
        assert result.exit_code == 0, result.output
        lorcast.assert_called_once()
        dreamborn_handle.assert_not_called()

    def test_source_lorcast(self, deck_path):
        result, lorcast, dreamborn_handle = self.run_cli([deck_path, 'dreamborn', '--source', ImageServer.LORCAST.value])
        assert result.exit_code == 0, result.output
        lorcast.assert_called_once()
        dreamborn_handle.assert_not_called()

    def test_source_dreamborn_with_prefer_lang(self, deck_path):
        result, lorcast, dreamborn_handle = self.run_cli([deck_path, 'dreamborn', '--source', 'dreamborn', '--prefer_lang', 'fr', '--prefer_lang', 'de'])
        assert result.exit_code == 0, result.output
        lorcast.assert_not_called()
        assert dreamborn_handle.call_args.args[0] == [DreambornLanguage.FRENCH, DreambornLanguage.GERMAN]

    def test_prefer_lang_requires_dreamborn(self, deck_path):
        result, lorcast, dreamborn_handle = self.run_cli([deck_path, 'dreamborn', '--prefer_lang', 'fr'])
        assert result.exit_code == 2
        assert '--prefer_lang requires --source dreamborn' in result.output
        lorcast.assert_not_called()
        dreamborn_handle.assert_not_called()


# --- Integration Tests for API and Image Fetching ---

@pytest.mark.integration
class TestLorcastAPI:
    """Test Lorcast API requests."""

    def test_lorcast_api_availability(self):
        """Test that Lorcast API is available and responding."""
        response = request_lorcast("https://api.lorcast.com/v0/cards/search?q=Elsa")
        assert response.status_code == 200
        json_data = response.json()
        assert 'results' in json_data

    def test_format_lorcast_query_epic(self):
        """Test that the epic variant resolves to the actual epic printing."""
        query = format_lorcast_query("Aladdin - Barreling Through", CardVariant.EPIC.value)
        response = request_lorcast(f'https://api.lorcast.com/v0/cards/search?q={query}')
        card = response.json()['results'][0]
        assert card['rarity'] == 'Epic'

    def test_format_lorcast_query_iconic(self):
        """Test that the iconic variant resolves to the actual iconic printing."""
        query = format_lorcast_query("Ariel - Ethereal Voice", CardVariant.ICONIC.value)
        response = request_lorcast(f'https://api.lorcast.com/v0/cards/search?q={query}')
        card = response.json()['results'][0]
        assert card['rarity'] == 'Iconic'

    def test_format_lorcast_query_promo(self):
        """Test that the promo variant resolves to the actual promo printing."""
        query = format_lorcast_query("Kuzco - Temperamental Emperor", CardVariant.PROMO.value)
        response = request_lorcast(f'https://api.lorcast.com/v0/cards/search?q={query}')
        card = response.json()['results'][0]
        assert card['rarity'] == 'Promo'

    def test_format_lorcast_query_specific_print(self):
        """Test that a set + collector number marker resolves to the exact printing."""
        query = format_lorcast_query("Mickey Mouse - True Friend", "set:P2 cn:15")
        response = request_lorcast(f'https://api.lorcast.com/v0/cards/search?q={query}')
        card = response.json()['results'][0]
        assert card['set']['code'] == 'P2'
        assert card['collector_number'] == '15'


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
        """Test fetching a single Lorcana card."""
        front_dir = temp_dirs

        # Use a very small decklist - just 1 card
        deck_text = "1 Elsa, Spirit of Winter"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.DREAMBORN, handle_card)

        # Check that at least one image was created
        files = os.listdir(front_dir)
        assert len(files) >= 1

        # Verify image file has content (> 0 bytes)
        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_with_quantity(self, temp_dirs):
        """Test fetching cards with quantity > 1."""
        front_dir = temp_dirs

        deck_text = "2 Magic Broom, Illuminary Keeper"

        handle_card = get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.DREAMBORN, handle_card)

        # Should have 2 copies of the card
        files = os.listdir(front_dir)
        assert len(files) == 2

        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0


@pytest.mark.integration
class TestDreambornAPI:
    """Test Dreamborn API requests."""

    def test_dreamborn_api_availability(self):
        """Test that Dreamborn API is available and responding."""
        response = request_dreamborn(DREAMBORN_CARDS_URL, {'name': 'Elsa', 'title': 'Spirit of Winter'})
        assert response.status_code == 200
        assert len(response.json()) > 0

    def test_search_hyphenated_name(self):
        printings = search_printings("Tick-Tock - Ever-Present Pursuer")
        assert all(p['name'] == 'Tick-Tock' for p in printings)

    def test_search_name_containing_comma(self):
        printings = search_printings("Fix-It Felix, Jr., Pint-Sized Hero")
        assert all(p['name'] == 'Fix-It Felix, Jr.' and p['title'] == 'Pint-Sized Hero' for p in printings)

    def test_print_marker_for_normal_set(self):
        """Test that *1-207* resolves to the Enchanted printing, not the Legendary one."""
        printing = select_printing("Elsa - Spirit of Winter", "set:1 cn:207", search_printings("Elsa - Spirit of Winter"))
        assert printing['rarity'] == 'enchanted'

    def test_print_marker_for_promo_set(self):
        printing = select_printing("Mickey Mouse - True Friend", "set:P2 cn:15", search_printings("Mickey Mouse - True Friend"))
        assert printing['number'] == '15/P2'


@pytest.mark.integration
class TestDreambornFullFetchWorkflow:
    """Integration tests for the complete card fetching workflow using Dreamborn."""

    @pytest.fixture
    def temp_dirs(self):
        """Create temporary directories for test output."""
        front_dir = tempfile.mkdtemp()
        yield front_dir
        shutil.rmtree(front_dir)

    def test_fetch_with_quantity(self, temp_dirs):
        """Test fetching cards with quantity > 1 using Dreamborn."""
        front_dir = temp_dirs

        deck_text = "2 Magic Broom, Illuminary Keeper"

        handle_card = dreamborn.get_handle_card([], front_dir)
        parse_deck(deck_text, DeckFormat.DREAMBORN, handle_card)

        files = sorted(os.listdir(front_dir))
        assert files == ['1Magic Broom, Illuminary Keeper1.webp', '1Magic Broom, Illuminary Keeper2.webp']

        for f in files:
            file_path = os.path.join(front_dir, f)
            assert os.path.getsize(file_path) > 0

    def test_fetch_preferred_language(self, temp_dirs):
        """Test fetching a French card image with --prefer_lang fr."""
        front_dir = temp_dirs

        handle_card = dreamborn.get_handle_card([DreambornLanguage.FRENCH], front_dir)
        parse_deck("1 Elsa - Spirit of Winter", DeckFormat.DREAMBORN, handle_card)

        assert os.listdir(front_dir) == ['1Elsa - Spirit of Winter1.webp']
