import os
from doit.task import clean_targets
import shutil


DOIT_CONFIG = {
        'default_tasks': ['html'],
        }


def task_pot():
    """Re-create .pot ."""
    server_path = os.path.join('mood', 'server', '__init__.py')
    return {
            'actions': [f'pybabel extract -o server.pot {server_path}'],
            'file_dep': [server_path],
            'targets': ['server.pot'],
            'clean': [clean_targets]
           }


def task_po():
    """Update translations."""
    tr_path = os.path.join('po', 'ru_RU.UTF-8', 'LC_MESSAGES')
    po_path = os.path.join(tr_path, 'mood.server.po')
    return {
            'actions': ['pybabel update --previous '
                        '--ignore-pot-creation-date -D mood.server -d po -i server.pot'],
            'file_dep': ['server.pot'],
            'targets': [po_path],
           }


def task_mo():
    """Compile translations."""
    tr_path = os.path.join('po', 'ru_RU.UTF-8', 'LC_MESSAGES')
    po_path = os.path.join(tr_path, 'mood.server.po')
    mo_path = os.path.join('mood', tr_path, 'mood.server.mo')
    return {
            'actions': [
                (os.makedirs, [os.path.dirname(mo_path)], {"exist_ok": True}),
                f'pybabel compile -D mood.server -l ru_RU.UTF-8 -d mood/po -i {po_path}'
            ],
            'file_dep': [po_path],
            'targets': [mo_path],
            'clean': [
                clean_targets,
                (shutil.rmtree, [os.path.join('mood', 'po')]),
                ],
           }


def task_html():
    """Make HTML documentation."""
    html_path = os.path.join('mood', 'docs')
    tr_path = os.path.join('po', 'ru_RU.UTF-8', 'LC_MESSAGES')
    mo_path = os.path.join('mood', tr_path, 'mood.server.mo')
    return {
            'actions': [f'sphinx-build -M html docs {html_path}'],
            'targets': ['build'],
            'file_dep': [mo_path],
            'clean': [(shutil.rmtree, [html_path])],
           }


def task_sdist():
    """Create sdist."""
    return {
            'actions': [
                'python -m build --sdist',
                ],
            'clean': [
                (shutil.rmtree, ['dist']),
                (shutil.rmtree, ['mood.egg-info']),
                ],
            }


def task_wheel():
    """Create wheel."""
    return {
            'actions': [
                'python -m build -n --wheel',
                ],
            'task_dep': [
                'mo',
                'html',
                ],
            'clean': [
                (shutil.rmtree, ['dist']),
                (shutil.rmtree, ['mood.egg-info']),
                (shutil.rmtree, ['build']),
                ],
            }


def task_test():
    """Preform tests."""
    tests = [(os.path.join('tests', test), test.rpartition('.')[0])
             for test in os.listdir('tests')]
    for test in tests:
        yield {'actions': [f'python -m unittest {test[0]}'],
               'name': test[1],
               'file_dep': [
                   os.path.join('mood', 'po', 'ru_RU.UTF-8', 'LC_MESSAGES', 'mood.server.mo'),
                   os.path.join('mood', 'server', '__init__.py'),
                   os.path.join('mood', 'client', '__init__.py'),
                   os.path.join('mood', 'common', '__init__.py'),
                   ],
               }
