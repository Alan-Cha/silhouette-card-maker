"""Summarize pytest JUnit XML results by plugin, as Markdown.

Used by the weekly test workflow. Each XML file is the result of one test job,
named results-<job>.xml, such as results-unit-3.12.xml or
results-integration.xml. A test counts as failed if it failed in any job.

Usage: python summarize_tests.py RESULTS.xml [RESULTS.xml ...]

Prints the Markdown summary. Exits with status 1 if any test failed.
"""

import re
import sys
import xml.etree.ElementTree as ElementTree
from collections import defaultdict
from os import path

PLUGIN_TEST_MODULE = re.compile(r'test_(\w+)_plugin$')
MAX_MESSAGE_LENGTH = 200


def group_name(classname: str) -> str:
    """The plugin that a test belongs to, or the test module for other tests."""
    module = classname.split('.')
    for part in module:
        match = PLUGIN_TEST_MODULE.match(part)
        if match:
            return match.group(1)

    for part in module:
        if part.startswith('test_'):
            return f'({part})'

    return f'({classname})'


def first_line(text: str) -> str:
    line = (text or '').strip().splitlines()[0] if (text or '').strip() else ''
    if len(line) > MAX_MESSAGE_LENGTH:
        line = line[:MAX_MESSAGE_LENGTH] + '...'
    return line.replace('|', '\\|')


def main(paths):
    # test id -> {'group', 'status', 'jobs', 'message'}
    tests = {}

    for results_path in paths:
        job = path.splitext(path.basename(results_path))[0].removeprefix('results-')
        root = ElementTree.parse(results_path).getroot()

        for case in root.iter('testcase'):
            classname = case.get('classname', '')
            test_id = f'{classname}::{case.get("name")}'
            test = tests.setdefault(test_id, {
                'group': group_name(classname),
                'status': 'passed',
                'jobs': [],
                'message': '',
            })

            problem = case.find('failure')
            if problem is None:
                problem = case.find('error')

            if problem is not None:
                test['status'] = 'failed'
                test['jobs'].append(job)
                test['message'] = test['message'] or first_line(problem.get('message') or problem.text)
            elif case.find('skipped') is not None and test['status'] == 'passed':
                test['status'] = 'skipped'

    groups = defaultdict(lambda: {'passed': 0, 'failed': 0, 'skipped': 0})
    for test in tests.values():
        groups[test['group']][test['status']] += 1

    failed_groups = sorted(name for name, counts in groups.items() if counts['failed'])
    passed_groups = sorted(name for name, counts in groups.items() if not counts['failed'])

    lines = []
    if failed_groups:
        lines.append(f'**{len(failed_groups)} of {len(groups)} plugins or test modules have failing tests.**')
    else:
        lines.append(f'**All {len(groups)} plugins and test modules passed.**')

    lines += ['', '| | Plugin or module | Passed | Failed | Skipped |', '|---|---|---|---|---|']
    for name in failed_groups + passed_groups:
        counts = groups[name]
        icon = '❌' if counts['failed'] else '✅'
        lines.append(f'| {icon} | {name} | {counts["passed"]} | {counts["failed"]} | {counts["skipped"]} |')

    if failed_groups:
        lines += ['', '### Failing tests', '']
        for name in failed_groups:
            lines += [f'**{name}**', '']
            for test_id, test in sorted(tests.items()):
                if test['group'] == name and test['status'] == 'failed':
                    jobs = ', '.join(sorted(test['jobs']))
                    test_name = test_id.split('::', 1)[1]
                    lines.append(f'- `{test_name}` ({jobs}): {test["message"]}')
            lines.append('')

    # The summary has emoji, which narrow console encodings such as cp1252 can't print
    sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(lines))
    return 1 if failed_groups else 0


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1:]))
