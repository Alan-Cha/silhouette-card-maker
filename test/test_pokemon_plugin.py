"""
Tests for the Pokemon plugin.
Tests deck format parsing, the conversion of decklist codes to Limitless codes,
the order of the image sources, and image fetching from the Limitless CDN, the
pokemontcg.io images CDN, and TCGdex.
"""
import os
import re
import shutil
import tempfile

import pytest
from requests.exceptions import HTTPError

from plugins.pokemon import limitless
from plugins.pokemon.deck_formats import DeckFormat, parse_deck, parse_limitless
from plugins.pokemon.limitless import (
    fetch_card_from_tcgdex,
    get_handle_card,
    limitless_card_id,
    normalize_card_number,
    request,
)

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

LIMITLESS_TCG = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/tpci/'
LIMITLESS_POCKET = 'https://limitlesstcg.nyc3.cdn.digitaloceanspaces.com/pocket/'
POKEMONTCG = 'https://images.pokemontcg.io/'
TCGDEX = 'https://assets.tcgdex.net/en/'


@pytest.fixture
def front_dir():
    front_dir = tempfile.mkdtemp()
    yield front_dir
    shutil.rmtree(front_dir)


def collect_cards(deck_text):
    parsed_cards = []
    def collect_card(index, name, set_id, card_no, quantity):
        parsed_cards.append({'name': name, 'set_id': set_id, 'card_no': card_no, 'quantity': quantity})

    parse_limitless(deck_text, collect_card)
    return parsed_cards


# --- Unit Tests for Deck Format Parsing ---

class TestLimitlessFormat:
    """Test Limitless format parsing."""

    def test_parse_limitless_basic(self):
        parsed_cards = collect_cards("1 Pikachu ex SVI 047\n3 Nest Ball SVI 181")

        assert parsed_cards == [
            {'name': 'Pikachu ex', 'set_id': 'SVI', 'card_no': '047', 'quantity': 1},
            {'name': 'Nest Ball', 'set_id': 'SVI', 'card_no': '181', 'quantity': 3},
        ]

    def test_parse_limitless_multi_word_name(self):
        parsed_cards = collect_cards("4 Professor's Research SVI 189")

        assert parsed_cards == [
            {'name': "Professor's Research", 'set_id': 'SVI', 'card_no': '189', 'quantity': 4},
        ]

    def test_parse_limitless_ptcgl_codes(self):
        """Lines with Pokemon TCG Live codes from the export are card lines."""
        parsed_cards = collect_cards("1 Octillery BRS-TG 3\n4 Fire Energy Energy 19\n1 Pikachu A1a 1")

        assert [(card['set_id'], card['card_no']) for card in parsed_cards] == [
            ('BRS-TG', '3'), ('Energy', '19'), ('A1a', '1'),
        ]

    def test_section_headers_and_empty_lines_are_skipped(self, capsys):
        deck_text = "Pokémon: 1\n1 Pikachu ex SVI 047\n\nTrainer: 3\n3 Nest Ball SVI 181\n\nEnergy: 0\nTotal Cards: 4"

        assert len(collect_cards(deck_text)) == 2
        assert 'not in this decklist format' not in capsys.readouterr().out

    @pytest.mark.parametrize('line', [
        # No set code, number in parentheses
        '3 Meowth ex (62)',
        '1 Chien-Pao (56)',
        # No quantity
        'Pikachu ex SVI 047',
        'Some notes about the deck',
    ])
    def test_unrecognized_lines_are_reported(self, line, capsys):
        deck_text = f"1 Pikachu ex SVI 047\n{line}\n3 Nest Ball SVI 181"

        assert len(collect_cards(deck_text)) == 2
        output = capsys.readouterr().out
        assert f'Error: "{line}" is not a card in this decklist format' in output
        assert f'Lines not in this decklist format: {[line]}' in output


class TestLimitlessCardId:
    """Test undoing the Pokemon TCG Live changes that the Limitless export makes."""

    @pytest.mark.parametrize('set_id, card_number, expected', [
        # Cards that the export does not change
        ('SVI', '47', ('SVI', '47')),
        ('A1', '94', ('A1', '94')),
        ('HIF', '50', ('HIF', '50')),
        ('SMP', '60', ('SMP', '60')),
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


class TestNormalizeCardNumber:
    """Test how card numbers are compared with TCGdex numbers."""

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


# --- Unit Tests for the Order of Image Sources (no network) ---

class FakeResponse:
    def __init__(self, content=b'', json_data=None):
        self.content = content
        self._json_data = json_data

    def json(self):
        return self._json_data


class FakeImageSources:
    """Replaces request() with fixed responses. Any other URL is a 404."""

    def __init__(self, responses):
        self.responses = responses
        self.requested_urls = []

    def __call__(self, url, params=None):
        self.requested_urls.append(url)
        key = (url, tuple(sorted(params.items()))) if params else url
        if key not in self.responses:
            raise HTTPError(f'404 for {url}')
        return self.responses[key]


@pytest.fixture
def fake_sources(monkeypatch):
    def install(responses):
        fake = FakeImageSources(responses)
        monkeypatch.setattr(limitless, 'request', fake)
        return fake
    return install


def read_only_file(front_dir):
    files = os.listdir(front_dir)
    assert len(files) == 1
    with open(os.path.join(front_dir, files[0]), 'rb') as f:
        return f.read()


class TestImageSourceOrder:
    """Test which image sources fetch_card tries, and in which order."""

    def test_old_set_uses_pokemontcg_cdn_only(self, fake_sources, front_dir):
        fake = fake_sources({POKEMONTCG + 'base1/16_hires.png': FakeResponse(b'zapdos')})

        get_handle_card(front_dir)(1, 'Zapdos', 'BS', '16')

        assert read_only_file(front_dir) == b'zapdos'
        assert fake.requested_urls == [POKEMONTCG + 'base1/16_hires.png']

    def test_modern_set_uses_limitless_tcg_folder(self, fake_sources, front_dir):
        fake = fake_sources({LIMITLESS_TCG + 'SVP/SVP_149_R_EN_LG.png': FakeResponse(b'pecharunt')})

        get_handle_card(front_dir)(1, 'Pecharunt', 'PR-SV', '149')

        assert read_only_file(front_dir) == b'pecharunt'
        assert fake.requested_urls == [LIMITLESS_TCG + 'SVP/SVP_149_R_EN_LG.png']

    def test_pocket_set_skips_tcg_folder_after_first_card(self, fake_sources, front_dir):
        fake = fake_sources({
            LIMITLESS_POCKET + 'A1/A1_094_EN_SM.webp': FakeResponse(b'pikachu'),
            LIMITLESS_POCKET + 'A1/A1_129_EN_SM.webp': FakeResponse(b'mewtwo'),
        })

        handle_card = get_handle_card(front_dir)
        handle_card(1, 'Pikachu', 'A1', '94')
        handle_card(2, 'Mewtwo ex', 'A1', '129')

        assert fake.requested_urls == [
            LIMITLESS_TCG + 'A1/A1_094_R_EN_LG.png',
            LIMITLESS_POCKET + 'A1/A1_094_EN_SM.webp',
            LIMITLESS_POCKET + 'A1/A1_129_EN_SM.webp',
        ]

    def test_decks_do_not_share_set_folders(self, fake_sources, front_dir):
        """What one deck learns about a set's folder does not carry over to the next deck."""
        fake = fake_sources({LIMITLESS_POCKET + 'A1/A1_094_EN_SM.webp': FakeResponse(b'pikachu')})

        get_handle_card(front_dir)(1, 'Pikachu', 'A1', '94')
        get_handle_card(front_dir)(2, 'Pikachu', 'A1', '94')

        assert fake.requested_urls.count(LIMITLESS_TCG + 'A1/A1_094_R_EN_LG.png') == 2

    def test_unknown_set_falls_back_to_tcgdex(self, fake_sources, front_dir):
        fake = fake_sources({
            (limitless.TCGDEX_CARDS_URL, (('name', 'eq:Charmander'),)): FakeResponse(json_data=[
                {'localId': 'SWSH001', 'image': TCGDEX + 'swsh/swshp/SWSH001'},
                {'localId': 'SWSH092', 'image': TCGDEX + 'swsh/swshp/SWSH092'},
                {'localId': 'SWSH093'},
            ]),
            TCGDEX + 'swsh/swshp/SWSH092/high.png': FakeResponse(b'charmander'),
        })

        get_handle_card(front_dir)(1, 'Charmander', 'XYZ', 'swsh92')

        assert read_only_file(front_dir) == b'charmander'
        assert fake.requested_urls == [
            LIMITLESS_TCG + 'XYZ/XYZ_swsh92_R_EN_LG.png',
            LIMITLESS_POCKET + 'XYZ/XYZ_swsh92_EN_SM.webp',
            limitless.TCGDEX_CARDS_URL,
            TCGDEX + 'swsh/swshp/SWSH092/high.png',
        ]

    def test_card_found_nowhere_is_reported(self, fake_sources, front_dir):
        fake_sources({
            (limitless.TCGDEX_CARDS_URL, (('name', 'eq:Not A Card'),)): FakeResponse(json_data=[]),
        })

        with pytest.raises(Exception, match='Failed to fetch card "Not A Card" \\(set: XYZ, number: 1\\)'):
            get_handle_card(front_dir)(1, 'Not A Card', 'XYZ', '1')
        assert os.listdir(front_dir) == []

    def test_quantity_writes_one_file_per_copy(self, fake_sources, front_dir):
        fake_sources({LIMITLESS_TCG + 'SVI/SVI_047_R_EN_LG.png': FakeResponse(b'\x89PNG\r\n\x1a\n')})

        parse_deck("3 Pikachu ex SVI 47", DeckFormat.LIMITLESS, get_handle_card(front_dir))

        assert sorted(os.listdir(front_dir)) == ['1Pikachu ex1.png', '1Pikachu ex2.png', '1Pikachu ex3.png']


# --- Integration Tests for API and Image Fetching ---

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
    ('1 Charizard-GX SMP 60', LIMITLESS_TCG + 'SMP/SMP_060_R_EN_LG.png'),
    ('1 Fire Energy Energy 19', LIMITLESS_TCG + 'SUM/SUM_R_R_EN_LG.png'),
    ('1 Octillery BRS-TG 3', LIMITLESS_TCG + 'BRS/BRS_TG3_R_EN_LG.png'),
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


def readme_example_decklist():
    """The example decklist in the Formats section of the plugin README."""
    with open(os.path.join(REPO_ROOT, 'plugins', 'pokemon', 'README.md'), encoding='utf-8') as f:
        readme = f.read()

    match = re.search(r'### `limitless`.*?```\n(.*?)```', readme, re.DOTALL)
    assert match, 'The README has no example decklist under "### `limitless`"'
    return match.group(1)


@pytest.mark.integration
class TestImageSources:
    """Test that each kind of card is downloaded from the right image."""

    @pytest.mark.parametrize('deck_text, expected_url', CARD_SOURCES)
    def test_card_source(self, front_dir, deck_text, expected_url):
        errors = []
        handle_card = get_handle_card(front_dir)
        def collect_errors(index, name, set_id, card_no, quantity):
            try:
                handle_card(index, name, set_id, card_no, quantity)
            except Exception as e:
                errors.append(e)

        parse_deck(deck_text, DeckFormat.LIMITLESS, collect_errors)

        assert not errors
        assert read_only_file(front_dir) == request(expected_url).content

    def test_tcgdex_no_match(self):
        with pytest.raises(Exception, match='No results found on TCGdex'):
            fetch_card_from_tcgdex('Charmander', '9999')


@pytest.mark.integration
class TestExampleDecklistFromDocumentation:
    """Test the example decklist that users copy from the README."""

    def test_readme_example_decklist(self, front_dir, capsys):
        deck_text = readme_example_decklist()
        expected_count = sum(int(line.split()[0]) for line in deck_text.splitlines() if line[:1].isdigit())

        parse_deck(deck_text, DeckFormat.LIMITLESS, get_handle_card(front_dir))

        output = capsys.readouterr().out
        assert 'Errors:' not in output
        assert 'not in this decklist format' not in output
        assert len(os.listdir(front_dir)) == expected_count
