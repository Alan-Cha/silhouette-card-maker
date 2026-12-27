"""
Check that every plugin follows the structure in CONTRIBUTING.md.

These tests read files only. They do not import the plugins or use the network.
"""
import ast
import os

import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PLUGINS_DIR = os.path.join(REPO_ROOT, 'plugins')


def find_plugins() -> list[str]:
    # A plugin is a directory in plugins/ with Python files. This leaves out
    # directories that hold only a leftover __pycache__.
    return sorted(
        name for name in os.listdir(PLUGINS_DIR)
        if os.path.isdir(os.path.join(PLUGINS_DIR, name))
        and any(f.endswith('.py') for f in os.listdir(os.path.join(PLUGINS_DIR, name)))
    )


PLUGINS = find_plugins()


def read(*path: str) -> str:
    with open(os.path.join(REPO_ROOT, *path), encoding='utf-8') as f:
        return f.read()


def plugin_modules(plugin: str) -> list[str]:
    directory = os.path.join(PLUGINS_DIR, plugin)
    return sorted(f for f in os.listdir(directory) if f.endswith('.py'))


def is_integration_marker(decorator: ast.expr) -> bool:
    # @pytest.mark.integration
    return ast.unparse(decorator) == 'pytest.mark.integration'


def collect_tests(tree: ast.Module) -> list[tuple[str, bool]]:
    """Return (test name, is integration test) for each test in a test module."""
    tests = []

    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and node.name.startswith('test_'):
            tests.append((node.name, any(is_integration_marker(d) for d in node.decorator_list)))
        elif isinstance(node, ast.ClassDef) and node.name.startswith('Test'):
            class_is_integration = any(is_integration_marker(d) for d in node.decorator_list)
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and item.name.startswith('test_'):
                    is_integration = class_is_integration or any(is_integration_marker(d) for d in item.decorator_list)
                    tests.append((f'{node.name}.{item.name}', is_integration))

    return tests


def test_plugins_found():
    assert PLUGINS, 'No plugins found in plugins/'


@pytest.mark.parametrize('plugin', PLUGINS)
def test_plugin_files(plugin):
    for file_name in ('fetch.py', 'deck_formats.py', 'README.md'):
        assert os.path.isfile(os.path.join(PLUGINS_DIR, plugin, file_name)), (
            f'plugins/{plugin}/ needs a {file_name}'
        )


@pytest.mark.parametrize('plugin', PLUGINS)
def test_plugin_docs(plugin):
    assert os.path.isfile(os.path.join(REPO_ROOT, 'hugo', 'content', 'plugins', f'{plugin}.md')), (
        f'Add a Hugo page for the plugin at hugo/content/plugins/{plugin}.md'
    )

    assert f'(plugins/{plugin}/README.md)' in read('README.md'), (
        f'Add the plugin to the plugin list in README.md, linking to plugins/{plugin}/README.md'
    )

    assert f'{{{{% ref "../plugins/{plugin}" %}}}}' in read('hugo', 'content', 'docs', 'create.md'), (
        'Add the plugin to the plugin list in hugo/content/docs/create.md'
    )

    assert f']({plugin})' in read('hugo', 'content', 'plugins', '_index.md'), (
        'Add the plugin to the plugin list in hugo/content/plugins/_index.md'
    )


@pytest.mark.parametrize('plugin', PLUGINS)
def test_plugin_uses_absolute_imports(plugin):
    for module in plugin_modules(plugin):
        tree = ast.parse(read('plugins', plugin, module))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level > 0:
                assert False, (
                    f'plugins/{plugin}/{module} line {node.lineno} uses a relative import. '
                    f'Import from plugins.{plugin}.<module> instead.'
                )


NONWORD_PATTERNS = {r'[^\w]', r'[^\w]+', r'\W', r'\W+'}


def removes_nonword_characters(node: ast.Call) -> bool:
    # sub(r'[^\w]', '', name) or re.sub(r'\W', '', name). Other replacements,
    # such as '+' to build a search query, are fine.
    func = node.func
    name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else None
    if name != 'sub' or len(node.args) < 2:
        return False

    pattern, replacement = node.args[0], node.args[1]
    return (
        isinstance(pattern, ast.Constant) and pattern.value in NONWORD_PATTERNS
        and isinstance(replacement, ast.Constant) and replacement.value == ''
    )


@pytest.mark.parametrize('plugin', PLUGINS)
def test_plugin_uses_clean_file_name(plugin):
    # Removing every non-word character also removes the spaces and punctuation
    # in card names. Use clean_file_name() from utilities.py for file names,
    # which removes only the characters that a file name cannot contain.
    for module in plugin_modules(plugin):
        tree = ast.parse(read('plugins', plugin, module))
        for node in ast.walk(tree):
            is_old_helper = (
                isinstance(node, (ast.FunctionDef, ast.Name, ast.Attribute))
                and 'remove_nonalphanumeric' in (getattr(node, 'name', None), getattr(node, 'id', None), getattr(node, 'attr', None))
            )
            assert not is_old_helper and not (isinstance(node, ast.Call) and removes_nonword_characters(node)), (
                f'plugins/{plugin}/{module} line {node.lineno} removes every non-word character from a name. '
                'Use clean_file_name() from utilities.py to put a card name in a file name.'
            )


@pytest.mark.parametrize('plugin', PLUGINS)
def test_plugin_tests(plugin):
    test_file = f'test_{plugin}_plugin.py'
    assert os.path.isfile(os.path.join(REPO_ROOT, 'test', test_file)), (
        f'Add tests for the plugin in test/{test_file}'
    )

    tree = ast.parse(read('test', test_file))

    class_names = {node.name for node in tree.body if isinstance(node, ast.ClassDef)}
    assert 'TestFullFetchWorkflow' in class_names, (
        f'test/{test_file} needs a TestFullFetchWorkflow class that fetches a real decklist'
    )

    tests = collect_tests(tree)
    assert any(is_integration for _, is_integration in tests), (
        f'test/{test_file} needs at least one test marked @pytest.mark.integration'
    )
    assert any(not is_integration for _, is_integration in tests), (
        f'test/{test_file} needs unit tests that run without the network'
    )
