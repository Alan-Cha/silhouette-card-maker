"""
Tests for create_pdf.py CLI.

Smoke test verifies the CLI runs end-to-end on local fixtures.
Output image tests render pages to PNG and do pixel-level comparison
against pre-generated expected images (see test/generate_expected_images.py).
"""
import json
import os
import subprocess
import sys
import tempfile
from unittest.mock import patch

import numpy as np
import pytest
from click.testing import CliRunner
from PIL import Image, ImageChops

from create_pdf import cli
from offset_pdf import offset_pdf
from pdf_cases import BACK_DIR, DS_DIR, EXPECTED_DIR, IMAGES_DIR, TEST_CASES

# The tests must not read the cards that the user keeps in game/
IMAGE_DIR_ARGS = [
    '--front_dir_path', 'test/basic/front',
    '--back_dir_path', 'test/basic/back',
    '--double_sided_dir_path', DS_DIR,
]

# --- Smoke Test ---

def test_basic_create_pdf():
    """Verify the CLI runs without error and produces a PDF."""
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as output_dir:
        output_path = os.path.join(output_dir, 'game.pdf')
        result = runner.invoke(cli, [
            '--front_dir_path', 'test/basic/front',
            '--back_dir_path', 'test/basic/back',
            '--double_sided_dir_path', DS_DIR,
            '--output_path', output_path,
        ])
        assert result.exit_code == 0
        assert os.path.exists(output_path)


def test_create_pdf_explains_permission_error():
    """When the PDF cannot be written, e.g. because a viewer has it open, say so."""
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as output_dir:
        output_path = os.path.join(output_dir, 'game.pdf')
        original_save = Image.Image.save

        def save(image, fp, *args, **kwargs):
            # Fail only for the output PDF, like a viewer holding it open on Windows.
            if fp == output_path:
                raise PermissionError(13, 'Permission denied')
            return original_save(image, fp, *args, **kwargs)

        with patch.object(Image.Image, 'save', save):
            result = runner.invoke(cli, [
                '--front_dir_path', 'test/basic/front',
                '--back_dir_path', 'test/basic/back',
                '--double_sided_dir_path', DS_DIR,
                '--output_path', output_path,
            ])
        assert result.exit_code == 1
        assert result.stderr == (
            f'Error: Cannot save PDF to "{output_path}" because permission was denied. '
            'Another program may have the PDF open. Please close the file and try again.\n'
        )


def test_offset_pdf_reports_missing_input(tmp_path):
    path = tmp_path / 'missing.pdf'
    result = CliRunner().invoke(offset_pdf, ['--pdf_path', str(path)])

    assert result.exit_code == 1
    assert result.stderr.startswith('Error: Cannot offset nonexistent PDF:')
    assert str(path) in result.stderr
    assert len(result.stderr.splitlines()) == 1


def test_offset_pdf_reports_bad_output_path(tmp_path):
    source = tmp_path / 'source.pdf'
    Image.new('RGB', (30, 40)).save(source)
    target = tmp_path / 'missing' / 'offset.pdf'
    result = CliRunner().invoke(offset_pdf, [
        '--pdf_path', str(source),
        '--output_pdf_path', str(target),
    ])

    assert result.exit_code == 1
    assert result.stderr.startswith(f'Error: Cannot save PDF to "{target}"')
    assert len(result.stderr.splitlines()) == 1


@pytest.mark.parametrize('name', ['missing', 'x' * 300])
@pytest.mark.parametrize('option,label', [
    ('--front_dir_path', 'Front'),
    ('--back_dir_path', 'Back'),
    ('--double_sided_dir_path', 'Double-sided'),
])
def test_create_pdf_reports_missing_directory(tmp_path, option, label, name):
    path = tmp_path / name
    result = CliRunner().invoke(cli, [option, str(path)])

    assert result.exit_code == 1
    assert result.stderr == f'Error: {label} image directory path "{path}" is invalid.\n'


@pytest.mark.parametrize('option,value,message', [
    ('--crop', '100', 'Cannot crop the whole card.'),
    ('--crop_backs', '3in', 'Cannot crop the whole card.'),
    ('--extend_edges', '372', 'Cannot extend the edges over the whole card.'),
    ('--extend_edges_backs', '2in', 'Cannot extend the edges over the whole card.'),
])
def test_create_pdf_reports_option_larger_than_card(tmp_path, option, value, message):
    result = CliRunner().invoke(cli, [
        *IMAGE_DIR_ARGS,
        '--output_path', str(tmp_path / 'game.pdf'),
        option, value,
    ])

    assert result.exit_code == 1
    assert result.stderr.startswith(f'Error: {message}')
    assert len(result.stderr.splitlines()) == 1


@pytest.mark.parametrize('command', [cli, offset_pdf])
def test_zero_ppi_is_a_usage_error(command):
    result = CliRunner().invoke(command, ['--ppi', '0'])

    assert result.exit_code == 2
    assert "Invalid value for '--ppi'" in result.stderr


def test_create_pdf_reports_all_cards_skipped():
    skip_args = [f'--skip={index}' for index in [*range(8), 0]]
    result = CliRunner().invoke(cli, [*IMAGE_DIR_ARGS, *skip_args])

    assert result.exit_code == 1
    assert result.stderr == 'Error: You cannot skip all cards per page\n'


@pytest.mark.parametrize('side,error', [
    ('front', SyntaxError('Truncated data')),
    ('front', RuntimeError('Failed to decode image')),
    ('front', ValueError('Marker length too small')),
    ('front', Image.DecompressionBombError('Image size exceeds limit')),
    ('back', Image.DecompressionBombError('Image size exceeds limit')),
    ('double-sided', Image.DecompressionBombError('Image size exceeds limit')),
])
def test_create_pdf_reports_unreadable_image(tmp_path, side, error):
    """Pillow does not only raise OSError for an image that it cannot read."""
    directories = {name: tmp_path / name for name in ('front', 'back', 'double-sided')}
    for directory in directories.values():
        directory.mkdir()
    Image.new('RGB', (30, 40)).save(directories['front'] / 'card.png')
    bad_image = directories[side] / 'card.png'
    Image.new('RGB', (30, 40)).save(bad_image)
    original_open = Image.open

    def open_image(path):
        if str(path) == str(bad_image):
            raise error
        return original_open(path)

    with patch.object(Image, 'open', open_image):
        result = CliRunner().invoke(cli, [
            '--front_dir_path', str(directories['front']),
            '--back_dir_path', str(directories['back']),
            '--double_sided_dir_path', str(directories['double-sided']),
            '--output_path', str(tmp_path / 'game.pdf'),
            '--ppi', '30',
        ])

    assert result.exit_code == 1
    assert result.stderr == f'Error: Failed to load {side} image "{bad_image}": {error}\n'


def fail_to_save_in(directory, error):
    """Raise error when an image is saved in directory. matplotlib also saves images, but in memory."""
    original_save = Image.Image.save

    def save(image, fp, *args, **kwargs):
        if str(fp).startswith(str(directory)):
            raise error
        return original_save(image, fp, *args, **kwargs)

    return patch.object(Image.Image, 'save', save)


@pytest.mark.parametrize('extra_args', [[], ['--output_images']])
def test_create_pdf_reports_full_disk(tmp_path, extra_args):
    with fail_to_save_in(tmp_path, OSError(28, 'No space left on device')):
        result = CliRunner().invoke(cli, [
            *IMAGE_DIR_ARGS,
            '--output_path', str(tmp_path / 'game.pdf'),
            '--ppi', '30',
            *extra_args,
        ])

    assert result.exit_code == 1
    assert result.stderr.startswith('Error: Cannot save ')
    assert result.stderr.endswith(': No space left on device\n')


def test_create_pdf_reports_file_in_output_path(tmp_path):
    (tmp_path / 'file').touch()
    result = CliRunner().invoke(cli, ['--output_path', str(tmp_path / 'file' / 'a' / 'b' / 'game.pdf')])

    assert result.exit_code == 1
    assert result.stderr.startswith('Error: Cannot create output directory')


def test_offset_pdf_reports_too_long_path(tmp_path):
    path = tmp_path / ('x' * 300)
    result = CliRunner().invoke(offset_pdf, ['--pdf_path', str(path)])

    assert result.exit_code == 1
    assert result.stderr.startswith('Error: Cannot ')
    assert str(path) in result.stderr


def test_offset_pdf_reports_damaged_page(tmp_path):
    path = tmp_path / 'game.pdf'
    path.write_bytes(
        b'%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj\n'
        b'2 0 obj<</Type/Pages/Kids[9 0 R]/Count 1>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF'
    )
    result = CliRunner().invoke(offset_pdf, ['--pdf_path', str(path)])

    assert result.exit_code == 1
    assert result.stderr == f'Error: Cannot read PDF "{path}": Failed to load page.\n'


@pytest.mark.parametrize('extra_layouts,message', [
    (None, 'Cannot read layout file'),
    ('<!DOCTYPE html>', 'Cannot read layout file'),
    ({'card_sizes': {'mine': {'width': '4cm', 'height': '6cm'}}}, 'Invalid layout "card_sizes.mine.width"'),
    ({
        'card_sizes': {'mine': {'width': '20in', 'height': '20in'}},
        'layouts': {'letter': {'mine': {'default': {'orientation': 'landscape', 'version': 1}}}},
    }, 'Cannot fit the cards on the paper'),
])
def test_scripts_report_bad_extra_layouts(tmp_path, extra_layouts, message):
    """create_pdf.py loads the layouts before it parses the options. offset_pdf.py does not need them."""
    path = tmp_path / 'extra.json'
    if extra_layouts is not None:
        path.write_text(extra_layouts if isinstance(extra_layouts, str) else json.dumps(extra_layouts))
    env = {**os.environ, 'SCM_EXTRA_LAYOUTS': str(path)}

    result = subprocess.run([
        sys.executable, 'create_pdf.py', '--card_size', 'mine',
        *IMAGE_DIR_ARGS, '--output_path', str(tmp_path / 'game.pdf'),
    ], env=env, capture_output=True, text=True)
    assert result.returncode == 1
    assert result.stderr.startswith(f'Error: {message}')
    assert len(result.stderr.splitlines()) == 1

    assert subprocess.run([sys.executable, 'offset_pdf.py', '--help'], env=env, capture_output=True).returncode == 0


@pytest.mark.parametrize('function', [
    'create_pdf.generate_pdf',
    'page_manager.compute_card_positions',
    'utilities.resolve_image_with_any_extension',
])
def test_create_pdf_keeps_unexpected_errors(function):
    bug = ValueError('unexpected error')
    with patch(function, side_effect=bug):
        result = CliRunner().invoke(cli, IMAGE_DIR_ARGS)

    assert result.exception is bug


@pytest.mark.parametrize('extra_args', [[], ['--output_images']])
@pytest.mark.parametrize('bug', [
    OSError('cannot write mode RGBA'),
    FileNotFoundError(2, 'No such file or directory', 'unrelated'),
])
def test_create_pdf_keeps_unexpected_save_errors(tmp_path, extra_args, bug):
    with fail_to_save_in(tmp_path, bug):
        result = CliRunner().invoke(cli, [
            *IMAGE_DIR_ARGS,
            '--output_path', str(tmp_path / 'game.pdf'),
            '--ppi', '30',
            *extra_args,
        ])

    assert result.exception is bug


# --- Output Image Tests ---
# These tests invoke the CLI with --output_images, rendering each PDF page to
# PNG, then compare pixel-by-pixel against the expected images in EXPECTED_DIR.

def assert_images_match(actual_dir, expected_dir, max_diff_fraction=0.005):
    """Compare all PNG files in actual_dir against expected_dir pixel-by-pixel.

    max_diff_fraction: fraction of pixels allowed to differ (default 0.5%).
    A small tolerance is needed because JPEG decompression and image resampling
    can produce slightly different pixel values across platforms (e.g. Windows
    vs Linux libjpeg), even when the layout logic is identical.
    """
    actual_files = sorted(f for f in os.listdir(actual_dir) if f.endswith('.png'))
    expected_files = sorted(f for f in os.listdir(expected_dir) if f.endswith('.png'))

    assert actual_files == expected_files, (
        f"File mismatch.\n  Actual: {actual_files}\n  Expected: {expected_files}"
    )

    for filename in actual_files:
        with Image.open(os.path.join(actual_dir, filename)) as actual_img, \
             Image.open(os.path.join(expected_dir, filename)) as expected_img:

            assert actual_img.size == expected_img.size, (
                f"{filename}: size mismatch {actual_img.size} != {expected_img.size}"
            )

            # Convert both to same mode for comparison
            actual_rgb = actual_img.convert('RGB')
            expected_rgb = expected_img.convert('RGB')

        diff = ImageChops.difference(actual_rgb, expected_rgb)
        if diff.getbbox() is not None:
            # Calculate how many pixels differ (any channel non-zero)
            diff_pixels = int(np.any(np.array(diff) != 0, axis=2).sum())
            total_pixels = actual_rgb.size[0] * actual_rgb.size[1]
            diff_fraction = diff_pixels / total_pixels
            if diff_fraction > max_diff_fraction:
                raise AssertionError(
                    f"{filename}: images differ. "
                    f"{diff_pixels}/{total_pixels} pixels differ "
                    f"({diff_fraction:.2%} > {max_diff_fraction:.2%} tolerance)."
                )


def run_output_images_test(test_name, extra_args=None):
    """Helper to run a create_pdf --output_images test case."""
    runner = CliRunner()
    expected_dir = os.path.join(EXPECTED_DIR, test_name)

    assert os.path.isdir(expected_dir), (
        f"Expected images directory not found: {expected_dir}. "
        f"Run 'python test/generate_expected_images.py' first."
    )

    with tempfile.TemporaryDirectory() as output_dir:
        args = [
            '--front_dir_path', IMAGES_DIR,
            '--back_dir_path', BACK_DIR,
            '--double_sided_dir_path', DS_DIR,
            '--output_path', os.path.join(output_dir, 'output.pdf'),
            '--output_images',
        ]
        if extra_args:
            args += extra_args

        result = runner.invoke(cli, args)
        assert result.exit_code == 0, (
            f"CLI failed with exit code {result.exit_code}.\n"
            f"Output: {result.output}\n"
            f"Exception: {result.exception}"
        )

        assert_images_match(output_dir, expected_dir)


@pytest.mark.parametrize("test_name,extra_args", TEST_CASES, ids=[n for n, _ in TEST_CASES])
def test_output_images(test_name, extra_args):
    run_output_images_test(test_name, extra_args)


# --- Borderless Tests ---

def test_borderless_create_pdf():
    """Verify the CLI runs with --borderless and produces a PDF."""
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as output_dir:
        output_path = os.path.join(output_dir, 'game.pdf')
        result = runner.invoke(cli, [
            '--front_dir_path', 'test/basic/front',
            '--back_dir_path', 'test/basic/back',
            '--double_sided_dir_path', DS_DIR,
            '--output_path', output_path,
            '--borderless',
        ])
        assert result.exit_code == 0, f"CLI failed: {result.output}\n{result.exception}"
        assert os.path.exists(output_path)


def test_borderless_a4_create_pdf():
    """Verify --borderless works with explicit paper size."""
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as output_dir:
        output_path = os.path.join(output_dir, 'game.pdf')
        result = runner.invoke(cli, [
            '--front_dir_path', 'test/basic/front',
            '--back_dir_path', 'test/basic/back',
            '--double_sided_dir_path', DS_DIR,
            '--output_path', output_path,
            '--borderless',
            '--paper_size', 'a4',
        ])
        assert result.exit_code == 0, f"CLI failed: {result.output}\n{result.exception}"
        assert os.path.exists(output_path)


def test_borderless_with_specialty_errors():
    """--borderless with --specialty should raise an error."""
    runner = CliRunner()
    with tempfile.TemporaryDirectory() as output_dir:
        output_path = os.path.join(output_dir, 'game.pdf')
        result = runner.invoke(cli, [
            '--front_dir_path', 'test/basic/front',
            '--back_dir_path', 'test/basic/back',
            '--output_path', output_path,
            '--borderless',
            '--specialty', 'letter-commander',
        ])
        assert result.exit_code != 0
