"""Build Memory.2.2 from this repository's pinned Memory.2 sources."""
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

ARM = 'v3-memory-2.2'
MODULES = ('v3_reply_limit.py', 'v3_conversation.py')
PATCHES = ('v3_memory_2_1.patch', 'v3_memory_2_2.patch')       # longer reply limits, then the conversations


def build():
    base = build_memory2()
    dest = base.rename(base.with_name(base.name.replace('v3-memory-2-', ARM + '-', 1)))
    for name in MODULES:
        shutil.copyfile(HERE / name, dest / POLICY / name)
    for name in PATCHES:
        subprocess.run(['git', 'apply', '--whitespace=error', str(HERE / name)], cwd=dest, check=True,
                       env={**os.environ, 'GIT_CEILING_DIRECTORIES': str(dest.parent)})
    manifest = dest / 'build.json'
    pinned = {**json.loads(manifest.read_bytes())['code_sha256'],
              **json.loads((HERE / 'source_hashes.json').read_bytes())}
    for name, digest in pinned.items():
        if sha256((dest / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'{name} differs from the {ARM} player')
    files = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted((dest / POLICY).glob('*.py'))}
    manifest.write_text(json.dumps(dict(arm=ARM, files=files, code_sha256=pinned), indent=2) + '\n')
    return dest


if __name__ == '__main__':
    print(build())
