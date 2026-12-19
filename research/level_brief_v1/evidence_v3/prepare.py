"""Build the opt-in harness in a new directory from the recorded 16-rule checkout."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import os
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
MANIFEST = json.loads((HERE / 'base_files.json').read_bytes())
BASE = MANIFEST['commit']
POLICY = Path('research/level_brief_v1')
CAPS = Path('reports/baseline_continue_v1/action_caps_human.json')
RESULTS = Path('reports/level_brief_v1/local_16rules_20261217/results.json')


def unpack(dest):
    """Use only pinned standalone sources, even in shallow clones or ZIP downloads."""
    for name, expected in MANIFEST['files'].items():
        data = (ROOT / name).read_bytes()
        if sha256(data).hexdigest() != expected:
            raise ValueError(f'{name} differs from the pinned baseline {BASE}')
        if Path(name) == RESULTS:
            continue
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    # Use the published limits, including the final WA30 extension.
    results = json.loads((ROOT / RESULTS).read_bytes())
    limits = {g['game'].split('-')[0]: g['action_cap'] for g in results['games']}
    config = json.loads((dest / CAPS).read_bytes())
    for game in config['games']:
        game['action_cap'] = limits[game['game']]
    (dest / CAPS).write_text(json.dumps(config, indent=2)+'\n')
    for relative in ('agent', 'reports/runs', 'environment_files', '.cache/local_games'):
        link = dest / relative
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(ROOT / relative, target_is_directory=True)


def build(*, with_history=False):
    cache = ROOT / '.cache/alternatives'
    cache.mkdir(parents=True, exist_ok=True)
    tree = Path(tempfile.mkdtemp(dir=cache, prefix='evidence-v3-'))
    unpack(tree)
    if with_history:
        for path in ('.cache/claude_arc_runs', 'reports/level_brief_v1/data'):
            link = tree / path
            link.parent.mkdir(exist_ok=True, parents=True)
            link.symlink_to(ROOT / path, target_is_directory=True)
    subprocess.run(['git', 'apply', '--whitespace=error', str(HERE / 'variant.patch')],
                   check=True, cwd=tree, env={**os.environ, 'GIT_CEILING_DIRECTORIES': str(cache)})
    shutil.copyfile(HERE / 'evidence.py', tree / POLICY / 'evidence.py')
    summary = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted((tree / POLICY).glob('*.py'))}
    (tree / 'build.json').write_text(json.dumps(dict(base=BASE, files=summary), indent=2)+'\n')
    return tree


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--with-history', action='store_true', help='Link local logs for restored-prefix checks')
    print(build(with_history=cli.parse_args().with_history))
