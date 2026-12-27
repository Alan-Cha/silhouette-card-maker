"""
Tests for the Pokemon plugin.
Tests deck format parsing and image fetching from the Limitless CDN, pokemontcg.io, and pokemoncard.io.
"""
import io
import os
import shutil
import tempfile
from unittest.mock import MagicMock, patch

import pytest
from PIL import Image
from requests.exceptions import HTTPError

from plugins.pokemon import pokemoncard_io
from plugins.pokemon.deck_formats import (
    DeckFormat,
    parse_deck,
    parse_limitless,
    parse_pokemoncardio_tts,
)
from plugins.pokemon.limitless import get_handle_card, request_limitless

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


class TestPokemonCardIoTTSFormat:
    """Test pokemoncard.io Tabletop Simulator format parsing."""

    def collect(self, deck_text):
        parsed_cards = []
        def collect_card(index, name, set_id, card_no, quantity):
            parsed_cards.append({
                'index': index,
                'name': name,
                'set_id': set_id,
                'card_no': card_no,
                'quantity': quantity
            })

        parse_pokemoncardio_tts(deck_text, collect_card)
        return parsed_cards

    def test_parse_pokemoncardio_tts_counts_copies(self):
        """Test that repeated card codes are counted into one card with a quantity."""
        deck_text = '["Exported from https://pokemoncard.io","sv8pt5-4","sv8pt5-4","sv6-130","sv6-130","sv6-130","me3-62"]'

        parsed_cards = self.collect(deck_text)

        assert parsed_cards == [
            {'index': 1, 'name': '', 'set_id': 'sv8pt5', 'card_no': '4', 'quantity': 2},
            {'index': 2, 'name': '', 'set_id': 'sv6', 'card_no': '130', 'quantity': 3},
            {'index': 3, 'name': '', 'set_id': 'me3', 'card_no': '62', 'quantity': 1},
        ]

    def test_parse_pokemoncardio_tts_card_numbers_with_letters(self):
        """Test that promo and subset card numbers with letters are not dropped."""
        deck_text = '["Exported from https://pokemoncard.io","swshp-SWSH001","swsh12pt5gg-GG05","ex10-A"]'

        parsed_cards = self.collect(deck_text)

        assert [(c['set_id'], c['card_no']) for c in parsed_cards] == [
            ('swshp', 'SWSH001'),
            ('swsh12pt5gg', 'GG05'),
            ('ex10', 'A'),
        ]

    def test_parse_pokemoncardio_tts_skips_header_and_invalid_entries(self, capsys):
        """Test that the header and entries that are not card codes are skipped and reported."""
        deck_text = '["Exported from https://pokemoncard.io","sv8pt5-4",42,"not a card"]'

        parsed_cards = self.collect(deck_text)

        assert len(parsed_cards) == 1
        output = capsys.readouterr().out
        assert 'Skipping: "Exported from https://pokemoncard.io"' in output
        assert 'Skipping: "42"' in output
        assert 'Skipping: "not a card"' in output

    def test_parse_pokemoncardio_tts_empty_decklist(self):
        """Test that an empty decklist has no cards."""
        assert self.collect('') == []
        assert self.collect('["Exported from https://pokemoncard.io"]') == []

    def test_parse_pokemoncardio_tts_invalid_json(self):
        """Test that text that is not JSON raises a ValueError."""
        with pytest.raises(ValueError):
            self.collect('1 Pikachu ex SVI 047')

    def test_parse_pokemoncardio_tts_not_an_array(self):
        """Test that JSON that is not an array raises a ValueError."""
        with pytest.raises(ValueError):
            self.collect('{"sv8pt5-4": 2}')

    def test_parse_pokemoncardio_tts_continues_after_error(self, capsys):
        """Test that a card that fails does not stop the other cards."""
        deck_text = '["sv8pt5-4","sv6-130"]'
        handled = []
        def handle_card(index, name, set_id, card_no, quantity):
            if set_id == 'sv8pt5':
                raise Exception('not found')
            handled.append(set_id)

        parse_pokemoncardio_tts(deck_text, handle_card)

        assert handled == ['sv6']
        assert 'Errors:' in capsys.readouterr().out

    def test_parse_deck_dispatches_to_pokemoncardio_tts(self):
        """Test that parse_deck accepts the pokemoncardio_tts format value."""
        parsed_cards = []
        parse_deck('["sv8pt5-4"]', 'pokemoncardio_tts', lambda *args: parsed_cards.append(args))

        assert len(parsed_cards) == 1


def make_png_bytes() -> bytes:
    buffer = io.BytesIO()
    Image.new('RGB', (10, 14), 'white').save(buffer, format='PNG')
    return buffer.getvalue()


def make_response(content: bytes = b'', content_type: str = 'image/png', status_error: bool = False) -> MagicMock:
    response = MagicMock()
    response.content = content
    response.headers = {'content-type': content_type}
    if status_error:
        response.raise_for_status.side_effect = HTTPError('404 Client Error')
    return response


class TestPokemonCardIoClient:
    """Test the pokemoncard.io client with the network mocked."""

    @pytest.fixture
    def front_dir(self):
        front_dir = tempfile.mkdtemp()
        yield front_dir
        shutil.rmtree(front_dir)

    def test_fetch_card_uses_hires_image(self, front_dir):
        """Test that the high-resolution image is used when it exists."""
        image = make_png_bytes()
        with patch.object(pokemoncard_io.session, 'get', return_value=make_response(image)) as mock_get, \
             patch.object(pokemoncard_io, 'sleep'):
            pokemoncard_io.fetch_card(1, 1, 'sv8pt5', '4', front_dir)

        assert mock_get.call_count == 1
        assert mock_get.call_args[0][0] == 'https://images.pokemoncard.io/images/sv8pt5/sv8pt5-4_hiresopt.jpg'
        assert os.listdir(front_dir) == ['1sv8pt5-41.png']

    def test_fetch_card_falls_back_to_standard_image(self, front_dir):
        """Test that a missing high-resolution image falls back to the standard image."""
        image = make_png_bytes()
        responses = [make_response(status_error=True), make_response(image)]
        with patch.object(pokemoncard_io.session, 'get', side_effect=responses) as mock_get, \
             patch.object(pokemoncard_io, 'sleep'):
            pokemoncard_io.fetch_card(1, 1, 'sv8pt5', '4', front_dir)

        assert mock_get.call_args[0][0] == 'https://images.pokemoncard.io/images/sv8pt5/sv8pt5-4.png'
        assert os.listdir(front_dir) == ['1sv8pt5-41.png']

    def test_fetch_card_hires_failure_does_not_affect_other_cards(self, front_dir):
        """Test that a missing high-resolution image is not remembered for the rest of the set."""
        image = make_png_bytes()
        responses = [make_response(status_error=True), make_response(image), make_response(image)]
        with patch.object(pokemoncard_io.session, 'get', side_effect=responses) as mock_get, \
             patch.object(pokemoncard_io, 'sleep'):
            pokemoncard_io.fetch_card(1, 1, 'sv8pt5', '4', front_dir)
            pokemoncard_io.fetch_card(2, 1, 'sv8pt5', '5', front_dir)

        assert mock_get.call_args[0][0] == 'https://images.pokemoncard.io/images/sv8pt5/sv8pt5-5_hiresopt.jpg'

    def test_fetch_card_rejects_non_image_response(self, front_dir):
        """Test that an HTML response is not saved as an image."""
        responses = [make_response(b'<html></html>', 'text/html'), make_response(b'<html></html>', 'text/html')]
        with patch.object(pokemoncard_io.session, 'get', side_effect=responses), \
             patch.object(pokemoncard_io, 'sleep'):
            with pytest.raises(Exception, match='Failed to fetch card'):
                pokemoncard_io.fetch_card(1, 1, 'sv8pt5', '4', front_dir)

        assert os.listdir(front_dir) == []

    def test_fetch_card_file_names_do_not_collide(self, front_dir):
        """Test that the card code in the file name keeps index 1 copy 11 apart from index 11 copy 1."""
        image = make_png_bytes()
        with patch.object(pokemoncard_io.session, 'get', return_value=make_response(image)), \
             patch.object(pokemoncard_io, 'sleep'):
            pokemoncard_io.fetch_card(1, 11, 'sve', '7', front_dir)
            pokemoncard_io.fetch_card(11, 1, 'sv6', '130', front_dir)

        files = os.listdir(front_dir)
        assert len(files) == 12
        assert '1sve-711.png' in files
        assert '11sv6-1301.png' in files


# --- Integration Tests for API and Image Fetching ---

@pytest.mark.integration
class TestLimitlessAPI:
    """Test Limitless CDN requests."""

    def test_limitless_cdn_availability(self):
        """Test that the Limitless CDN is available and responding."""
        # Pikachu ex from Scarlet & Violet base set
        response = request_limitless(
            "https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/SVI/SVI_047_R_EN_LG.png"
        )
        assert response.status_code == 200
        assert len(response.content) > 0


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

    def test_fetch_tts_decklist(self, temp_dirs):
        """Test fetching a pokemoncard.io Tabletop Simulator decklist."""
        front_dir = temp_dirs

        deck_text = '["Exported from https://pokemoncard.io","sv8pt5-4","sv8pt5-4","swshp-SWSH001"]'

        handle_card = pokemoncard_io.get_handle_card(front_dir)
        parse_deck(deck_text, DeckFormat.POKEMONCARDIO_TTS, handle_card)

        files = sorted(os.listdir(front_dir))
        assert files == ['1sv8pt5-41.jpg', '1sv8pt5-42.jpg', '2swshp-SWSH0011.jpg']

        for f in files:
            with Image.open(os.path.join(front_dir, f)) as image:
                assert image.height > 1000
