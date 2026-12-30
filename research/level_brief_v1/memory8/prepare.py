"""Build one Memory.8 comparison player from this repository's pinned Memory.2 sources."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from research.level_brief_v1.memory2.prepare import POLICY, build as build_memory2

ARMS = {'A': 'v3-memory-4', 'B': 'v3-memory-8b', 'C': 'v3-memory-8c', 'D': 'v3-memory-8d'}


def build(variant):
    arm = ARMS[variant]
    base = build_memory2()
    dest = base.rename(base.with_name(base.name.replace('v3-memory-2-', arm + '-', 1)))
    manifest = dest / 'build.json'
    pinned = json.loads(manifest.read_bytes())['code_sha256']
    expected = json.loads((HERE / 'source_hashes.json').read_bytes())
    for key in (['A'] if variant == 'A' else ['A', variant]):
        patch = HERE / (ARMS[key].replace('-', '_') + '.patch')
        subprocess.run(['git', 'apply', '--whitespace=error', str(patch)], cwd=dest, check=True,
                       env={**os.environ, 'GIT_CEILING_DIRECTORIES': str(dest.parent)})
        for name in expected[key]:
            if name not in pinned:
                shutil.copyfile(HERE / Path(name).name, dest / name)
        pinned.update(expected[key])
    for name, digest in pinned.items():
        if sha256((dest / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'{name} differs from the verified {arm} build')
    files = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted((dest / POLICY).glob('*.py'))}
    info = dict(arm=arm, variant=variant, files=files, code_sha256=pinned)
    manifest.write_text(json.dumps(info, indent=2) + '\n')
    return dest


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('variant', choices=ARMS, type=str.upper)
    print(build(cli.parse_args().variant))
