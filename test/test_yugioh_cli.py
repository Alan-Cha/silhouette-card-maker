"""Offline regression tests for partial deck-download failures."""
from click.testing import CliRunner
import pytest
import requests

from plugins.yugioh import fetch, ygoprodeck


@pytest.mark.parametrize('failure', [requests.HTTPError('404 missing card'), requests.Timeout('timed out')])
def test_failed_download_does_not_stop_later_cards(tmp_path, monkeypatch, failure):
    deck = tmp_path / 'deck.ydk'
    deck.write_text('#main\n1\n89631139\n89631139\n#extra\n!side\n')
    front = tmp_path / 'front'
    monkeypatch.setattr(fetch, 'front_directory', str(front))
    monkeypatch.setattr(fetch, 'double_sided_directory', str(tmp_path / 'double'))
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        if url.endswith('/1.jpg'):
            raise failure
        response = requests.Response()
        response.status_code = 200
        response._content = b'synthetic card image'
        return response

    monkeypatch.setattr(ygoprodeck.session, 'get', get)
    monkeypatch.setattr(ygoprodeck, 'sleep', lambda _: None)
    result = CliRunner().invoke(fetch.cli, [str(deck), 'ydk'])
    assert result.exit_code == 0, result.output
    assert len(calls) == 2
    assert (front / '89631139_1.jpg').read_bytes() == b'synthetic card image'
    assert (front / '89631139_2.jpg').read_bytes() == b'synthetic card image'
    assert not (front / '1_1.jpg').exists()
    assert 'Error:' in result.output
    assert str(failure) in result.output
    assert 'Errors: [(1,' in result.output


def test_successful_deck_has_no_error_summary(tmp_path, monkeypatch):
    deck = tmp_path / 'deck.ydk'
    deck.write_text('#main\n89631139\n')
    monkeypatch.setattr(fetch, 'front_directory', str(tmp_path / 'front'))
    monkeypatch.setattr(fetch, 'double_sided_directory', str(tmp_path / 'double'))
    monkeypatch.setattr(fetch, 'fetch_card_art', lambda *args: None)
    result = CliRunner().invoke(fetch.cli, [str(deck), 'ydk'])
    assert result.exit_code == 0
    assert 'Error' not in result.output


def test_all_failed_cards_are_reported(tmp_path, monkeypatch):
    deck = tmp_path / 'deck.ydk'
    deck.write_text('#main\n1\n2\n')
    monkeypatch.setattr(fetch, 'front_directory', str(tmp_path / 'front'))
    monkeypatch.setattr(fetch, 'double_sided_directory', str(tmp_path / 'double'))
    attempted = []

    def fail(passcode, quantity, directory):
        attempted.append(passcode)
        raise OSError(f'Cannot write card {passcode}')

    monkeypatch.setattr(fetch, 'fetch_card_art', fail)
    result = CliRunner().invoke(fetch.cli, [str(deck), 'ydk'])
    assert result.exit_code == 0
    assert attempted == [1, 2]
    assert "Errors: [(1, 'Cannot write card 1'), (2, 'Cannot write card 2')]" in result.output
